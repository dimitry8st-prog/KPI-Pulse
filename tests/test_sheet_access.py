from unittest.mock import patch
import pytest
from src.data_loader import DataLoader


def test_reject_before_credentials():
    with patch("src.data_loader.ServiceAccountCredentials.from_json_keyfile_name") as auth:
        with pytest.raises(ValueError):
            DataLoader().load_google_sheets("https://example.invalid/d/test")
        auth.assert_not_called()


def test_reader_scope_and_sheet():
    with patch("src.data_loader.ServiceAccountCredentials.from_json_keyfile_name") as auth, patch("src.data_loader.gspread.authorize") as client:
        sheet = client.return_value.open_by_key.return_value.sheet1
        sheet.get_all_records.return_value = [{"month": "2026-01"}]
        df = DataLoader().load_google_sheets("https://docs.google.com/spreadsheets/d/demo_1/edit#gid=1")
        assert df.month.tolist() == ["2026-01"]
        client.return_value.open_by_key.assert_called_once_with("demo_1")
        assert auth.call_args.args[1] == ["https://www.googleapis.com/auth/spreadsheets.readonly"]
