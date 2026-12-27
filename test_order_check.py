import io
from datetime import datetime
from pathlib import Path
import tempfile
import unittest
from order_check import lookup, run


class Check(unittest.TestCase):
    def test_rescan(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/'orders.csv'
            def read(raw='14284'):
                return lookup(raw, path, datetime(2026, 12, 27, 9, 5))
            self.assertEqual(read(), 'ERROR')
            header = 'job,status,kits,revision\n'
            for status in ['READY', 'HOLD', 'CANCELLED', 'CHECK']:
                path.write_text(header+'14284,'+status+',8,B\n')
                for value in ['14284','job-14284','JOB 14284']:
                    self.assertEqual(read(value), 'OC1 14284 '+status+' 8 B 0905')
            for value in ['99999','BOX-14284','14284-2','14284\n14283']:
                self.assertEqual(read(value),'UNKNOWN')
            for bad in ['14284,READY,8,B\n'*2,'14284,READY,8,BC','14284,HOLD','14284,READY,-2,C']:
                path.write_text(header+bad)
                self.assertEqual(read(), 'ERROR')

    def test_serial(self):
        port = io.BytesIO()
        from order_check import SAMPLE
        run(['JOB-14284','99999'], port, SAMPLE)
        self.assertRegex(port.getvalue(),rb'^WAIT\nWAIT\nOC1 14284 READY 8 B [0-9]{4}\nWAIT\nUNKNOWN\n$')
