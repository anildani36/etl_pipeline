import json
import logging

import pytest
from lxml import etree

from storage.file_storage import FileStorage  # replace with actual import


@pytest.fixture
def temp_storage(tmp_path):
    """Create FileStorage with temporary directory."""
    return FileStorage(output_dir=tmp_path)


def test_output_directory_created(tmp_path):
    output_dir = tmp_path / "nested" / "dir"
    FileStorage(output_dir=output_dir)

    assert output_dir.exists()
    assert output_dir.is_dir()


def test_save_json_creates_file_and_writes_content(temp_storage, tmp_path):
    data = {"name": "Anil", "role": "platform engineer"}
    file_path = tmp_path / "test.json"

    temp_storage.save_json(data, file_path)

    assert file_path.exists()

    with open(file_path, "r", encoding="utf-8") as f:
        loaded = json.load(f)

    assert loaded == data


def test_save_json_logs_messages(temp_storage, tmp_path, caplog):
    caplog.set_level(logging.INFO)

    data = {"key": "value"}
    file_path = tmp_path / "log_test.json"

    temp_storage.save_json(data, file_path)

    assert "Saving json data" in caplog.text
    assert "Finished saving json data" in caplog.text


def test_save_xml_creates_valid_xml_file(temp_storage, tmp_path):
    root = etree.Element("root")
    child = etree.SubElement(root, "child")
    child.text = "hello"

    file_path = tmp_path / "test.xml_tools"

    temp_storage.save_xml(root, file_path)

    assert file_path.exists()

    # Parse written XML to verify correctness
    parsed_tree = etree.parse(str(file_path))
    parsed_root = parsed_tree.getroot()

    assert parsed_root.tag == "root"
    assert parsed_root.find("child").text == "hello"


def test_save_xml_logs_messages(temp_storage, tmp_path, caplog):
    caplog.set_level(logging.INFO)

    root = etree.Element("root")
    file_path = tmp_path / "log_test.xml_tools"

    temp_storage.save_xml(root, file_path)

    assert "Saving xml_tools data" in caplog.text
    assert "Finished saving xml_tools data" in caplog.text
