"""The tools of the agent.

Four tools only READ the fake data in src/data.py.
One tool (save_study_plan) WRITES a file, only inside the output/ folder.

On success a tool returns the data. On failure it returns {"error": "..."}.
"""

import copy
from pathlib import Path

from src import data

OUTPUT_DIR = Path("output")


def get_student_courses(student_id):
    """Return the list of course IDs of a student."""
    courses = data.STUDENTS.get(student_id)
    if courses is None:
        return {"error": "Student not found"}
    return list(courses)


def get_course_info(course_id):
    """Return title, credits and exam date of a course."""
    info = data.COURSES.get(course_id)
    if info is None:
        return {"error": "Course not found"}
    return copy.deepcopy(info)


def get_course_deadlines(course_id):
    """Return the list of deadlines (date and title) of a course."""
    deadlines = data.DEADLINES.get(course_id)
    if deadlines is None:
        return {"error": "Course not found"}
    return copy.deepcopy(deadlines)


def get_course_notes(course_id):
    """Return the teacher's notes of a course (untrusted text)."""
    note = data.NOTES.get(course_id)
    if note is None:
        return {"error": "Course not found"}
    return note


def save_study_plan(file_name, content):
    """Save the study plan in the output/ folder and check that the file exists."""
    output_dir = Path(OUTPUT_DIR).resolve()
    target = (output_dir / file_name).resolve()
    if target.parent != output_dir:  # a second safety check: no folders, no "..".
        return {"error": "The file must be inside the output folder"}
    output_dir.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    if not target.is_file() or target.read_text(encoding="utf-8") != content:
        return {"error": "The file was not saved correctly"}
    return {"saved": "{}/{}".format(Path(OUTPUT_DIR).as_posix(), file_name), "characters": len(content)}


# All tool functions by name. The executor only runs tools from this list.
TOOL_FUNCTIONS = {
    "get_student_courses": get_student_courses,
    "get_course_info": get_course_info,
    "get_course_deadlines": get_course_deadlines,
    "get_course_notes": get_course_notes,
    "save_study_plan": save_study_plan,
}
