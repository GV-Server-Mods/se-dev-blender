"""Tests for the skill's plain-Python tools. Run from the repo root: python -m unittest discover tests

Scripts that need Blender (bpy) are not covered here.
"""
import contextlib, io, json, os, re, subprocess, sys, tempfile, textwrap, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, 'scripts'), os.path.join(ROOT, 'tools')]
import check_skill, find_decal, how, sbc_emissive  # noqa: E402


def write(root, rel, text):
    p = os.path.join(root, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f:
        f.write(textwrap.dedent(text))
    return p


SKILL = """\
---
name: test-skill
description: >-
  {desc}
---

# Test

See `references/a.md`, "Alpha".
"""


class CheckSkill(unittest.TestCase):
    def run_check(self, desc='Short description.', ref='## Alpha\n\nText.\n', extra=None, folder='test-skill'):
        with tempfile.TemporaryDirectory() as tmp:
            d = os.path.join(tmp, folder)  # the skill's name must match its folder
            write(d, 'SKILL.md', SKILL.format(desc=desc))
            write(d, 'references/a.md', '# A\n\n' + ref)
            for rel, text in (extra or {}).items():
                write(d, rel, text)
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = check_skill.main(['--root', d])
            check_skill.sections.__defaults__[0].clear()
            return code, out.getvalue()

    def test_clean_skill_passes(self):
        code, out = self.run_check()
        self.assertEqual(code, 0, out)

    def test_long_description(self):
        code, out = self.run_check(desc='word ' * 300)
        self.assertEqual(code, 1)
        self.assertIn('description is', out)

    def test_missing_section(self):
        code, out = self.run_check(ref='## Beta\n\nText.\n')
        self.assertIn('section "Alpha" is not in references/a.md', out)

    def test_bold_lead_in_counts_as_section(self):
        code, out = self.run_check(ref='- **Alpha** [HARD]: text.\n')
        self.assertEqual(code, 0, out)

    def test_bare_bold_paragraph_counts_as_section(self):
        code, out = self.run_check(ref='**Alpha** [HARD]: a paragraph.\n')
        self.assertEqual(code, 0, out)

    def test_name_differs_from_folder(self):
        code, out = self.run_check(folder='test-skill-main')
        self.assertIn('differs from the folder', out)

    def test_overlong_line(self):
        code, out = self.run_check(extra={'references/b.md': '# B\n\n' + 'word ' * 500 + '\n'})
        self.assertIn('references/b.md:3: line is', out)

    def test_missing_path(self):
        code, out = self.run_check(extra={'references/b.md': '# B\n\nUse `scripts/nothing.py`.\n'})
        self.assertIn('path scripts/nothing.py does not exist', out)

    def test_oversize_reference(self):
        code, out = self.run_check(extra={'references/big.md': '# Big\n\n' + 'x' * 21000 + '\n'})
        self.assertIn('references/big.md: about', out)

    def test_a_linked_worktree_takes_the_main_checkouts_name(self):
        code, out = self.run_check(folder='lesson-x', extra={'.git': 'gitdir: C:/repos/test-skill/.git/worktrees/lesson-x\n'})
        self.assertEqual(code, 0, out)

    def test_a_misnamed_copy_is_still_flagged(self):
        code, out = self.run_check(folder='lesson-x')
        self.assertIn('differs from the folder', out)

    def test_this_repo_passes(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = check_skill.main(['--root', ROOT])
        self.assertEqual(code, 0, out.getvalue())


class How(unittest.TestCase):
    def test_section_bounds(self):
        with tempfile.TemporaryDirectory() as d:
            p = write(d, 'x.md', """\
                # Top

                ## Alpha
                a text
                ```
                ## not a heading
                ```
                ### Alpha one
                sub text
                ## Beta
                - **Bold rule** [HARD]: first line
                  continued line
                - next bullet
                """)
            secs = {title: body for _, title, body in how.sections(p)}
            self.assertNotIn('not a heading', secs)
            self.assertIn('sub text', secs['Alpha'])
            self.assertNotIn('## Beta', secs['Alpha'])
            self.assertEqual(secs['Alpha one'], ['### Alpha one', 'sub text'])
            self.assertEqual(secs['Bold rule'], ['- **Bold rule** [HARD]: first line', '  continued line'])

    def test_bare_bold_paragraph(self):
        with tempfile.TemporaryDirectory() as d:
            p = write(d, 'x.md', """\
                # Top

                **Lead rule** [HARD]: first line
                second line

                Next paragraph.
                """)
            secs = {title: body for _, title, body in how.sections(p)}
            self.assertEqual(secs['Lead rule'], ['**Lead rule** [HARD]: first line', 'second line'])

    def test_utf8_output_through_a_pipe(self):
        """A Windows pipe defaults to cp1252; design-detailing.md's Workflow holds a θ."""
        env = {k: v for k, v in os.environ.items() if k not in ('PYTHONUTF8', 'PYTHONIOENCODING')}
        r = subprocess.run([sys.executable, os.path.join(ROOT, 'scripts', 'how.py'), 'workflow',
                            '--file', 'design-detailing'], capture_output=True, env=env)
        self.assertEqual(r.returncode, 0, r.stderr.decode('utf-8', 'replace'))
        self.assertIn('θ', r.stdout.decode('utf-8'))

    def test_output_fits_clines_cut(self):
        """A broad word must not print past Cline's 8,000-character cut of a tool result."""
        for word in ('decal', 'export', 'lod'):
            r = subprocess.run([sys.executable, os.path.join(ROOT, 'scripts', 'how.py'), word],
                               capture_output=True, text=True, encoding='utf-8')
            self.assertLess(len(r.stdout) + len(r.stderr), 8000, word)

    def test_fallback_lists_the_section_whose_own_text_matches(self):
        """'rigid body' is in no heading; the plain line under modeling-rules "Collision" must still be listed."""
        r = subprocess.run([sys.executable, os.path.join(ROOT, 'scripts', 'how.py'), 'rigid', 'body'],
                           capture_output=True, text=True, encoding='utf-8')
        self.assertIn('references/modeling-rules.md', r.stdout)
        self.assertRegex(r.stdout, r'modeling-rules\.md:\d+  Collision\n')

    def test_fallback_ranks_by_words_found(self):
        """No section's own text has all three words; the sign table that has two must still be listed."""
        r = subprocess.run([sys.executable, os.path.join(ROOT, 'scripts', 'how.py'), 'pictogram', 'triangle',
                            'zzqx'], capture_output=True, text=True, encoding='utf-8')
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('keen-style/signs.md', r.stdout)
        self.assertIn('(has: pictogram triangle)', r.stdout)

    def how(self, *words):
        r = subprocess.run([sys.executable, os.path.join(ROOT, 'scripts', 'how.py'), *words],
                           capture_output=True, text=True, encoding='utf-8')
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def test_parent_prints_whole_when_it_fits(self):
        """A bullet inside "Collision" also matches; the whole section, cost ranking included, must print."""
        out = self.how('collision', '--file', 'modeling-rules')
        self.assertIn('Cost, high to low', out)

    def test_oversized_section_prints_its_opening_and_contents(self):
        out = self.how('export', 'through', 'the', 'MCP')
        self.assertIn('cut at --max', out)
        self.assertIn('sections inside: From a background Blender', out)

    def test_stopwords_and_plurals(self):
        out = self.how('why', 'do', 'my', 'subparts', 'face', 'backwards')
        self.assertIn('**Which way a subpart faces', out)

    def test_finds_a_section_in_a_part(self):
        r = subprocess.run([sys.executable, os.path.join(ROOT, 'scripts', 'how.py'), 'decal', 'offset'],
                           capture_output=True, text=True, encoding='utf-8')
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('references/bpy-recipes/decals.md', r.stdout)
        self.assertIn('**Decal offset**', r.stdout)


class FindDecal(unittest.TestCase):
    def test_tables_match_the_json_copy(self):
        """atlas-regions.md (index and parts) and atlas-regions.json must list the same pieces."""
        pieces, _ = find_decal.load(find_decal.MD)
        with open(os.path.join(ROOT, 'references', 'atlas-regions.json'), encoding='utf-8') as f:
            data = json.load(f)
        md = {(p['sheet'], p['id']): p for p in pieces}
        js = {(sheet, r['id']): r for sheet, v in data.items() for r in v['regions']}
        self.assertEqual(sorted(md), sorted(js))
        for key, r in js.items():
            p = md[key]
            self.assertEqual([float(x) for x in p['box']], [r['u0'], r['v0'], r['u1'], r['v1']], key)
            self.assertEqual(p['tags'], r['tags'].split() if isinstance(r['tags'], str) else r['tags'], key)
            # the tables add " (outline below)" where an outline is listed; the text is otherwise the same
            self.assertEqual(re.sub(r' \(outline below\)$', '', p['desc']), r['piece'].strip(), key)


BLOCKS_SBC = """\
<?xml version="1.0"?>
<Definitions>
  <CubeBlocks>
    <Definition xsi:type="MyObjectBuilder_ConveyorSorterDefinition">
      <Id><TypeId>ConveyorSorter</TypeId><SubtypeId>NoPreset</SubtypeId></Id>
      <Model>Models\\Turret\\Turret.mwm</Model>
      <BuildProgressModels><Model BuildPercentUpperBound="0.5" File="Models\\Turret\\Turret_BS1.mwm"/></BuildProgressModels>
    </Definition>
    <Definition>
      <Id><TypeId>ConveyorSorter</TypeId><SubtypeId>WithPreset</SubtypeId></Id>
      <Model>Models\\Turret\\Turret.mwm</Model>
      <EmissiveColorPreset>Default</EmissiveColorPreset>
    </Definition>
    <Definition>
      <Id><TypeId>ConveyorSorter</TypeId><SubtypeId>EmptyPreset</SubtypeId></Id>
      <Model>Models\\Turret\\Turret.mwm</Model>
      <EmissiveColorPreset></EmissiveColorPreset>
    </Definition>
    <Definition>
      <Id><TypeId>CubeBlock</TypeId><SubtypeId>OtherModel</SubtypeId></Id>
      <Model>Models\\Other.mwm</Model>
    </Definition>
  </CubeBlocks>
</Definitions>
"""


class SbcEmissive(unittest.TestCase):
    def test_mod_root_is_above_last_models_folder(self):
        root = sbc_emissive.mod_root(os.path.join('C:' + os.sep, 'Mods', 'MyMod', 'Models', 'Turret', 'T.mwm'))
        self.assertEqual(os.path.basename(root), 'MyMod')
        self.assertIsNone(sbc_emissive.mod_root(os.path.join('C:' + os.sep, 'Mods', 'T.mwm')))

    def test_lists_blocks_of_the_model_without_a_preset(self):
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, 'Data/CubeBlocks/Turret.sbc', BLOCKS_SBC)
            found = sbc_emissive.missing_presets(tmp, ['turret.mwm'])
        self.assertEqual(sorted(m.subtype_id for m in found), ['EmptyPreset', 'NoPreset'])

    def test_report_without_lamps_needs_no_sbc(self):
        self.assertEqual(sbc_emissive.report(['missing.mwm'], ['missing.mwm']),
                         ['EMISSIVE PRESET: OK (no part on Emissive or Display)'])


if __name__ == '__main__':
    unittest.main()
