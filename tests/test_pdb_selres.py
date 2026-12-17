#!/usr/bin/env python
# -*- coding: utf-8 -*-
#
# Copyright 2018 João Pedro Rodrigues
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#    http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""
Unit Tests for `pdb_selres`.
"""

import os
import sys
import unittest
from unittest.mock import patch

from config import data_dir
from utils import OutputCapture


class TestTool(unittest.TestCase):
    """
    Generic class for testing tools.
    """

    def setUp(self):
        # Dynamically import the module
        name = 'pdbtools.pdb_selres'
        self.module = __import__(name, fromlist=[''])

    def exec_module(self):
        """
        Execs module.
        """

        with OutputCapture() as output:
            try:
                self.module.main()
            except SystemExit as e:
                self.retcode = e.code

        self.stdout = output.stdout
        self.stderr = output.stderr

        return

    def test_step_from_stdin(self):
        lines = [
            'HEADER    EXAMPLE\n',
            'ATOM      1  N   ALA A  10\n',
            'ATOM      2  CA  ALA A  10\n',
            'ATOM      3  CA  GLY A  14\n',
            'REMARK    BETWEEN RESIDUES\n',
            'HETATM    4  O   HOH A  25\n',
            'END\n',
        ]
        with patch('sys.stdin') as stdin:
            stdin.isatty.return_value = False
            stdin.__iter__.return_value = iter(lines)
            fh, residues = self.module.check_input(['-::2'])

        self.assertEqual(next(fh), lines[0])
        self.assertEqual(list(self.module.run(fh, residues)),
                         [lines[1], lines[2], lines[4], lines[5], lines[6]])

    def test_range_1(self):
        """$ pdb_selres -1:5 data/dummy.pdb"""

        # Simulate input
        sys.argv = ['', '-1:5', os.path.join(data_dir, 'dummy.pdb')]

        # Execute the script
        self.exec_module()

        # Validate results
        self.assertEqual(self.retcode, 0)
        self.assertEqual(len(self.stdout), 160)
        self.assertEqual(len(self.stderr), 0)

    def test_range_2(self):
        """$ pdb_selres -1: data/dummy.pdb"""

        # Simulate input
        sys.argv = ['', '-1:', os.path.join(data_dir, 'dummy.pdb')]

        # Execute the script
        self.exec_module()

        # Validate results
        self.assertEqual(self.retcode, 0)
        self.assertEqual(len(self.stdout), 195)
        self.assertEqual(len(self.stderr), 0)

    def test_range_3(self):
        """$ pdb_selres -:-1 data/dummy.pdb"""

        # Simulate input
        sys.argv = ['', '-:-1', os.path.join(data_dir, 'dummy.pdb')]

        # Execute the script
        self.exec_module()

        # Validate results
        self.assertEqual(self.retcode, 0)
        self.assertEqual(len(self.stdout), 25)
        self.assertEqual(len(self.stderr), 0)

    def test_range_4(self):
        """$ pdb_selres -::5 data/dummy.pdb"""

        # Simulate input
        sys.argv = ['', '-::5', os.path.join(data_dir, 'dummy.pdb')]

        # Execute the script
        self.exec_module()

        # Validate results
        self.assertEqual(self.retcode, 0)
        self.assertEqual(len(self.stdout), 63)
        self.assertEqual(len(self.stderr), 0)

    def test_range_5(self):
        """$ pdb_selres -6:6 data/dummy.pdb"""

        # Simulate input
        sys.argv = ['', '-6:6', os.path.join(data_dir, 'dummy.pdb')]

        # Execute the script
        self.exec_module()

        # Validate results
        self.assertEqual(self.retcode, 0)
        self.assertEqual(len(self.stdout), 31)
        self.assertEqual(len(self.stderr), 0)

    def test_invalid_range_1(self):
        """$ pdb_selres --9998:: data/dummy.pdb"""

        # Simulate input
        sys.argv = ['', '--9998::', os.path.join(data_dir, 'dummy.pdb')]

        # Execute the script
        self.exec_module()

        # Validate results
        self.assertEqual(self.retcode, 1)
        self.assertEqual(len(self.stdout), 0)
        self.assertEqual(self.stderr[0][:22],
                         "ERROR!! Residue number")


    def test_invalid_range_2(self):
        """$ pdb_selres -:10000: data/dummy.pdb"""

        # Simulate input
        sys.argv = ['', '-:10000:', os.path.join(data_dir, 'dummy.pdb')]

        # Execute the script
        self.exec_module()

        # Validate results
        self.assertEqual(self.retcode, 1)
        self.assertEqual(len(self.stdout), 0)
        self.assertEqual(self.stderr[0][:22],
                         "ERROR!! Residue number")


    def test_invalid_range_3(self):
        """$ pdb_selres -::: data/dummy.pdb"""

        # Simulate input
        sys.argv = ['', '-:::', os.path.join(data_dir, 'dummy.pdb')]

        # Execute the script
        self.exec_module()

        # Validate results
        self.assertEqual(self.retcode, 1)
        self.assertEqual(len(self.stdout), 0)
        self.assertEqual(self.stderr[0][:21],
                         "ERROR!! Residue range")

    def test_invalid_range_4(self):
        """$ pdb_selres -5:1:: data/dummy.pdb"""

        # Simulate input
        sys.argv = ['', '-5:1::', os.path.join(data_dir, 'dummy.pdb')]

        # Execute the script
        self.exec_module()

        # Validate results
        self.assertEqual(self.retcode, 1)
        self.assertEqual(len(self.stdout), 0)
        self.assertEqual(self.stderr[0][:21],
                         "ERROR!! Residue range")

    def test_file_not_found(self):
        """$ pdb_selres not_existing.pdb"""

        afile = os.path.join(data_dir, 'not_existing.pdb')
        sys.argv = ['', afile]

        self.exec_module()

        self.assertEqual(self.retcode, 1)  # exit code is 1 (error)
        self.assertEqual(len(self.stdout), 0)  # nothing written to stdout
        self.assertEqual(self.stderr[0][:22],
                         "ERROR!! File not found")  # proper error message

    @unittest.skipIf(os.getenv('SKIP_TTY_TESTS'), 'skip on GHA - no TTY')
    def test_file_missing(self):
        """$ pdb_selres -1:10"""

        sys.argv = ['', '-1:10']

        self.exec_module()

        self.assertEqual(self.retcode, 1)
        self.assertEqual(len(self.stdout), 0)  # no output
        self.assertEqual(self.stderr[0],
                         "ERROR!! No data to process!")

    @unittest.skipIf(os.getenv('SKIP_TTY_TESTS'), 'skip on GHA - no TTY')
    def test_helptext(self):
        """$ pdb_selres"""

        sys.argv = ['']

        self.exec_module()

        self.assertEqual(self.retcode, 1)  # ensure the program exited gracefully.
        self.assertEqual(len(self.stdout), 0)  # no output
        self.assertEqual(self.stderr, self.module.__doc__.split("\n")[:-1])

    def test_invalid_option(self):
        """$ pdb_selres -A:B data/dummy.pdb"""

        sys.argv = ['', '-A:B', os.path.join(data_dir, 'dummy.pdb')]

        self.exec_module()

        self.assertEqual(self.retcode, 1)
        self.assertEqual(len(self.stdout), 0)
        self.assertEqual(self.stderr[0][:31],
                         "ERROR!! Not a valid number: 'A'")

    def test_not_an_option(self):
        """$ pdb_selres 20 data/dummy.pdb"""

        sys.argv = ['', '20', os.path.join(data_dir, 'dummy.pdb')]

        self.exec_module()

        self.assertEqual(self.retcode, 1)
        self.assertEqual(len(self.stdout), 0)
        self.assertEqual(self.stderr[0],
                         "ERROR! First argument is not an option: '20'")


if __name__ == '__main__':
    from config import test_dir

    mpath = os.path.abspath(os.path.join(test_dir, '..'))
    sys.path.insert(0, mpath)  # so we load dev files before  any installation

    unittest.main()
