"""Tests for the skill's plain-Python tools. Run from the repo root: python -m unittest discover tests

Scripts that need Blender (bpy) are not covered here.
"""
import contextlib, io, json, os, re, struct, subprocess, sys, tempfile, textwrap, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, 'scripts'), os.path.join(ROOT, 'tools')]
import check_skill, export_target, find_decal, how, keen_check, mwm_mesh, mwm_rename, sbc_emissive, texture_stretch  # noqa: E402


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


class ExportTarget(unittest.TestCase):
    """A repository with its main checkout, one linked worktree, and a second repository beside them."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = tmp.name
        os.makedirs(os.path.join(self.root, 'main/.git/worktrees/task'))
        os.makedirs(os.path.join(self.root, 'other/.git'))
        gitdir = os.path.join(self.root, 'main', '.git', 'worktrees', 'task').replace(os.sep, '/')
        write(self.root, 'task/.git', 'gitdir: %s\n' % gitdir)
        self.blend = write(self.root, 'task/Source/a.blend', '')

    def other(self, folder):
        return export_target.other_checkout(self.blend, os.path.join(self.root, folder))

    def test_another_checkout_of_the_same_repository_is_found(self):
        self.assertEqual(self.other('main/Content/Models/New'), os.path.join(self.root, 'main'))

    def test_own_checkout_other_repository_and_no_repository_pass(self):
        self.assertEqual([self.other(d) for d in ('task/Content/Models', 'other/Models', 'Mods/Models')], [None] * 3)

    def warnings(self, *folders):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            export_target.warn_other_checkouts(self.blend, [os.path.join(self.root, f) for f in folders])
        return out.getvalue().splitlines()

    def test_another_checkout_is_warned_about_and_does_not_stop_the_run(self):
        lines = self.warnings('task/Content/Models', 'main/Content/Models')
        self.assertEqual(len(lines), 1, lines)
        self.assertIn('EXPORT WARNING', lines[0])
        self.assertIn(os.path.join(self.root, 'main/Content/Models'), lines[0])
        self.assertIn('--mod <mod folder', lines[0])

    def test_no_warning_outside_another_checkout(self):
        self.assertEqual(self.warnings('task/Content/Models', 'other/Models', 'Mods/Models'), [])

    @unittest.skipUnless(sys.platform == 'win32', 'the lock uses msvcrt')
    def test_a_second_export_into_one_folder_stops(self):
        held = export_target.lock(self.root)
        with self.assertRaisesRegex(RuntimeError, 'another export is writing'):
            export_target.lock(self.root)
        held.close()
        export_target.lock(self.root).close()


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


def mwm(sections):
    """A small .mwm: header, tag index and the sections, as MwmBuilder lays them out."""
    s = lambda t: mwm_rename.w7(len(t.encode())) + t.encode()  # noqa: E731
    i = lambda n: struct.pack('<i', n)  # noqa: E731
    head = s('Debug') + i(1) + s('Version:01157001') + i(len(sections))
    at = len(head) + sum(len(s(tag)) + 4 for tag, _ in sections)
    index, body = b'', b''
    for tag, data in sections:
        index += s(tag) + i(at + len(body))
        body += s(tag) + data
    return head + index + body


class MwmFiles(unittest.TestCase):
    s = staticmethod(lambda t: mwm_rename.w7(len(t)) + t.encode())
    i = staticmethod(lambda n: struct.pack('<i', n))

    def model(self, name, extra=()):
        s, i = self.s, self.i
        lods = i(1) + bytes(4) + s('Models\\Guns\\%s_LOD1' % name) + s('RENDER')
        dummies = i(1) + s('subpart_' + name) + bytes(64) + i(1) + s('file') + s('Models\\Guns\\%s_Barrel' % name)
        return mwm([('Dummies', dummies), ('LODs', lods), ('Vertices', i(0)), *extra])

    def test_rename_changes_every_model_name_and_nothing_else(self):
        for new in ('Thor', 'Name With Spaces', 'Long' * 40):
            with self.subTest(new=new):
                out, count = mwm_rename.rename(self.model('Gun'), 'Gun_', new + '_')
                self.assertEqual(count, 2)
                self.assertEqual(mwm_rename.rename(out, new + '_', 'Gun_')[0], self.model('Gun'))
        self.assertEqual(mwm_rename.rename(self.model('Hurricane'), 'Hurricane', 'Thor'), (self.model('Thor'), 3))

    def test_rename_stops_on_a_material_name(self):
        parts = ('MeshParts', self.i(1) + self.s('Hurricane_Metal'))
        with self.assertRaises(mwm_rename.UnknownName):
            mwm_rename.rename(self.model('Hurricane', [parts]), 'Hurricane', 'Thor')

    def test_rename_writes_nothing_when_one_file_stops(self):
        with tempfile.TemporaryDirectory() as tmp:
            src, dst = os.path.join(tmp, 'src'), os.path.join(tmp, 'dst')
            os.makedirs(src)
            bad = self.model('Hurricane', [('MeshParts', self.s('Hurricane_Metal'))])
            for name, data in (('Hurricane.mwm', self.model('Hurricane')), ('Hurricane_LOD1.mwm', bad)):
                with open(os.path.join(src, name), 'wb') as f:
                    f.write(data)
            with self.assertRaises(SystemExit):
                mwm_rename.main(src, dst, 'Hurricane', 'Thor')
            self.assertFalse(os.path.exists(dst))

    def test_mesh_read_follows_a_stub_to_its_geometry(self):
        geometry = mwm([('Vertices', self.i(1) + struct.pack('<4e', 1, 2, 3, 1)), ('MeshParts', self.i(0))])
        stub = mwm([('GeometryDataAsset', self.s('Models\\Cubes\\Gun_LOD0'))])
        with tempfile.TemporaryDirectory() as tmp:
            folder = os.path.join(tmp, 'Models', 'Cubes')
            os.makedirs(folder)
            for name, data in (('Gun.mwm', stub), ('Gun_LOD0.mwm', geometry)):
                with open(os.path.join(folder, name), 'wb') as f:
                    f.write(data)
            self.assertEqual(mwm_mesh.read(os.path.join(folder, 'Gun.mwm')), ([(1.0, 2.0, 3.0)], []))


class TextureStretch(unittest.TestCase):
    """A 1 m square of two triangles with a texture place for each corner."""
    corners = [(0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (1.0, 1.0, 0.0), (0.0, 1.0, 0.0)]
    triangles = [(0, 1, 2), (0, 2, 3)]

    def find(self, places, material='Rubber', technique='MESH'):
        return texture_stretch.find(self.corners, places, [(material, technique, self.triangles)])

    def square(self, across, up):
        return [(0.0, 0.0), (across, 0.0), (across, up), (0.0, up)]

    def test_an_even_texture_passes_however_it_is_turned(self):
        for places in (self.square(0.4, 0.4), self.square(0.4, -0.4), [(0.0, 0.0), (0.3, 0.3), (0.0, 0.6), (-0.3, 0.3)]):
            self.assertEqual(self.find(places), texture_stretch.Findings([], []))

    def test_a_stretched_surface_is_one_line_and_no_smear(self):
        found = self.find(self.square(0.2, 0.6))
        self.assertEqual(found.smears, [])
        self.assertAlmostEqual(found.stretches[0].ratio, 3.0)
        self.assertAlmostEqual(found.stretches[0].area, 1.0)

    def test_a_triangle_across_a_mirror_line_is_smeared(self):
        smears = self.find([(0.0, 0.0), (0.4, 0.0), (0.4, 0.4), (0.4, 0.4)]).smears
        self.assertEqual([(s.ratio, round(s.area, 6)) for s in smears], [(float('inf'), 0.5)])
        self.assertAlmostEqual(smears[0].centre[2], 2 / 3)      # the game's y is Blender's z

    def test_decals_lamps_and_plain_spots_are_left_out(self):
        smeared = self.square(0.01, 0.9)
        self.assertEqual(len(self.find(smeared).smears), 2)
        for places, material, technique in ((smeared, 'Rubber', 'DECAL'), (smeared, 'EmissiveAtlas', 'MESH'),
                                            (self.square(0.0, 0.001), 'Rubber', 'MESH')):
            self.assertEqual(self.find(places, material, technique), texture_stretch.Findings([], []))

    def test_report_reads_a_file_and_names_the_last_count(self):
        s, i = MwmFiles.s, MwmFiles.i

        def model(places):
            part = bytes(4) + i(6) + struct.pack('<6i', 0, 1, 2, 0, 2, 3) + b'\x01' + s('Rubber') + i(0) + i(0) + s('MESH')
            return mwm([('Vertices', i(4) + b''.join(struct.pack('<4e', *c, 1) for c in self.corners)),
                        ('TexCoords0', i(4) + b''.join(struct.pack('<2e', *p) for p in places)), ('MeshParts', i(1) + part)])
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, 'Wheel.mwm')
            with open(path, 'wb') as f:
                f.write(model(self.square(0.2, 0.6)))
            lines = texture_stretch.report([path], {path: model(self.square(0.4, 0.4))})
        self.assertEqual(lines[0], 'STRETCHED TEXTURE: LOOK Wheel.mwm: 1, 0 in the last export')
        self.assertIn('3.0 to 1 over 1.0 m2', lines[1])


class DecalGapLimit(unittest.TestCase):
    def test_side_plate_at_6_m_allows_a_decal_on_the_first_free_grid_point(self):
        side = {'c': (6.25, 0.0, 0.0), 'n': (1.0, 0.0, 0.0)}
        self.assertAlmostEqual(keen_check.pack_step_mm(side), 5.86, places=2)
        self.assertGreater(keen_check.gap_limit_mm(side), 7.8)
        self.assertLess(keen_check.gap_limit_mm(side), 12.0)

    def test_near_the_origin_the_limit_is_3_mm(self):
        self.assertEqual(keen_check.gap_limit_mm({'c': (1.0, 0.0, 0.0), 'n': (1.0, 0.0, 0.0)}), 3.0)


if __name__ == '__main__':
    unittest.main()
