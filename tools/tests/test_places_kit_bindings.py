"""Synthetic assets only. No catalogue build, NIF files or studio session."""
from contextlib import ExitStack
import hashlib
import json
import unittest
from unittest.mock import patch

import numpy as np

from tools.places import kit_bindings as kb


class KitBindings(unittest.TestCase):
    def setUp(self):
        base = "Trial.esp:000001"
        row = {"model": "trial.nif", "type": "CONT", "key": base, "plugin": "Trial.esp"}
        self.catalogue = {base: row}
        record = hashlib.sha256(json.dumps(row, sort_keys=True).encode()).hexdigest()
        self.choices = {"letters": dict(base=base, model=row["model"], record=record)}
        tris = np.array([[[-35., 0., -7.], [35., 0., -7.], [0., 14., 28.]]])
        shape = dict(model=row["model"], tris=tris, lo=tris.min((0, 1)), hi=tris.max((0, 1)))
        stack = ExitStack()
        self.addCleanup(stack.close)
        self.mesh = stack.enter_context(patch.object(kb, "_nif", return_value=b"synthetic"))
        self.read = stack.enter_context(patch.object(kb.layout, "measure", return_value=shape))
        self.markers = stack.enter_context(patch.object(kb.use_space, "markers", return_value=[]))

    def measured(self):
        return json.loads(json.dumps(kb.measure(self.choices, self.catalogue)))

    def test_shared_model_measured_once_and_original_fields_preserved(self):
        self.choices["cash"] = dict(self.choices["letters"])
        result = self.measured()
        self.read.assert_called_once()
        self.mesh.assert_called_once()
        m = result["letters"]["measured"]
        self.assertEqual(m["size_m"], [1., .2, .5])
        self.assertEqual(m["lo_m"], [-.5, 0., -.1])
        self.assertEqual(result["cash"]["base"], self.choices["cash"]["base"])
        self.assertNotIn("measured", self.choices["cash"])
        kb.verify(result, self.catalogue)

    def test_changed_nif_with_unchanged_record_and_geometry(self):
        result = self.measured()
        self.mesh.return_value = b"new moving lid"
        with self.assertRaisesRegex(ValueError, "letters.*nif_sha256"):
            kb.verify(result, self.catalogue)

    def test_changed_triangle_with_same_bounds(self):
        result = self.measured()
        self.read.return_value["tris"][0, 2, 0] += 1
        with self.assertRaisesRegex(ValueError, "triangles_sha256"):
            kb.verify(result, self.catalogue)

    def test_marker_position_and_entry_mask(self):
        row = next(iter(self.catalogue.values()))
        row["type"] = "FURN"
        self.choices["letters"]["record"] = hashlib.sha256(json.dumps(row, sort_keys=True).encode()).hexdigest()
        self.markers.return_value = [(0., 35., 70., .5, 1, 3)]
        result = self.measured()
        mark = result["letters"]["measured"]["markers"][0]
        self.assertEqual(mark, dict(xyz_m=[0., .5, 1.], heading=.5, kind=1, entry=3))
        self.markers.return_value = [(0., 35., 70., .5, 1, 1)]
        with self.assertRaisesRegex(ValueError, "markers"):
            kb.verify(result, self.catalogue)

    def test_refuse_unselected_missing_or_stale(self):
        for bad in ({}, {"letters": [self.choices["letters"]]}, self.choices):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                kb.verify(bad, self.catalogue)
        result = self.measured()
        next(iter(self.catalogue.values()))["plugin"] = "Override.esp"
        with self.assertRaisesRegex(ValueError, "stale"):
            kb.verify(result, self.catalogue)

    def test_refuse_unreadable_and_nonfinite(self):
        self.mesh.return_value = None
        with self.assertRaisesRegex(ValueError, "winning NIF"):
            self.measured()
        self.mesh.return_value = b"synthetic"
        self.read.return_value["tris"][0, 0, 0] = np.nan
        with self.assertRaisesRegex(ValueError, "geometry"):
            self.measured()
