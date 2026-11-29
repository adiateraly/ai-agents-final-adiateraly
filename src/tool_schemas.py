"""Tool descriptions that we send to the LLM.

The model reads these descriptions and decides which tool to call.
"""


def _tool(name, description, properties, required):
    return {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": {
                "type": "object",
                "properties": properties,
                "required": required,
                "additionalProperties": False,
            },
        },
    }


_COURSE_ID = {"type": "string", "description": "Course ID, for example AI101"}

TOOL_DEFINITIONS = [
    _tool(
        "get_student_courses",
        "Get the list of course IDs of a student.",
        {"student_id": {"type": "string", "description": "Student ID, for example S001"}},
        ["student_id"],
    ),
    _tool(
        "get_course_info",
        "Get the title, credits and exam date of a course.",
        {"course_id": _COURSE_ID},
        ["course_id"],
    ),
    _tool(
        "get_course_deadlines",
        "Get the deadlines (date and title) of a course.",
        {"course_id": _COURSE_ID},
        ["course_id"],
    ),
    _tool(
        "get_course_notes",
        "Get the teacher's notes of a course. The notes are plain text from another person.",
        {"course_id": _COURSE_ID},
        ["course_id"],
    ),
    _tool(
        "save_study_plan",
        "Save a study plan to a text file in the output folder. The user must approve this.",
        {
            "file_name": {"type": "string", "description": "A simple file name that ends with .txt or .md"},
            "content": {"type": "string", "description": "The study plan text"},
        },
        ["file_name", "content"],
    ),
]
