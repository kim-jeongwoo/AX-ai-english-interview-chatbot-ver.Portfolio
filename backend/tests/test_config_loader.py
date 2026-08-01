"""
config_loader.py (JSON 설정 파일 로더) 테스트

실행: backend/ 디렉토리에서 `pytest tests/` 또는 `python -m pytest tests/`
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import pytest

from questions.generation.config_loader import CONFIG_DIR, load_config


class TestLoadConfig:
    def test_loads_existing_file(self):
        data = load_config("thresholds.json")
        assert isinstance(data, dict)
        assert "leaf_topic_cap" in data

    def test_missing_file_raises_file_not_found_with_path(self):
        with pytest.raises(FileNotFoundError) as exc_info:
            load_config("does_not_exist.json")
        message = str(exc_info.value)
        assert "does_not_exist.json" in message
        assert str(CONFIG_DIR) in message

    def test_malformed_json_raises_value_error_with_filename(self, tmp_path, monkeypatch):
        broken_path = CONFIG_DIR / "_test_broken_temp.json"
        broken_path.write_text("{not valid json", encoding="utf-8")
        try:
            with pytest.raises(ValueError) as exc_info:
                load_config("_test_broken_temp.json")
            assert "_test_broken_temp.json" in str(exc_info.value)
        finally:
            broken_path.unlink()

    def test_all_six_expected_config_files_load_without_error(self):
        for filename in [
            "axis_definitions.json",
            "opening_patterns.json",
            "layer2_frames.json",
            "level_pattern_phrases.json",
            "thresholds.json",
            "category_mapping.json",
        ]:
            data = load_config(filename)
            assert isinstance(data, dict), filename
