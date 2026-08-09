from fastapi import (
    FastAPI,
    UploadFile,
    File,
    HTTPException
)

from fastapi.middleware.cors import CORSMiddleware

from datetime import datetime

import os
import shutil
import hashlib

from backend.gemini_service import (
    analyze_document,
    generate_daily_summary
)

from backend.database import (
    create_tasks_table,
    get_connection
)


# ==========================================
# App
# ==========================================

app = FastAPI(
    title="Life Admin Autopilot"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# ==========================================
# Setup
# ==========================================

UPLOAD_FOLDER = "uploads"

os.makedirs(
    UPLOAD_FOLDER,
    exist_ok=True
)

create_tasks_table()


# ==========================================
# Date helper
# ==========================================

def parse_date(value):

    if not value:
        return None

    formats = [
        "%Y-%m-%d",
        "%d %b %Y",
        "%d %B %Y",
        "%d-%m-%Y",
        "%d/%m/%Y",
        "%B %d, %Y"
    ]

    for fmt in formats:

        try:

            return datetime.strptime(
                value.strip(),
                fmt
            ).date()

        except ValueError:
            pass

    return None


# ==========================================
# File validation
# ==========================================

ALLOWED_TYPES = {
    "application/pdf",
    "image/png",
    "image/jpeg",
    "image/jpg",
    "image/webp"
}


def validate_file(file):

    if file.content_type not in ALLOWED_TYPES:

        raise HTTPException(
            status_code=400,
            detail=(
                "Unsupported file type. "
                "Upload PDF, PNG, JPG or WEBP."
            )
        )


# ==========================================
# File hash
# ==========================================

def calculate_hash(file_path):

    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:

        while chunk := file.read(8192):

            sha256.update(chunk)

    return sha256.hexdigest()


# ==========================================
# Home
# ==========================================

@app.get("/")
def home():

    return {
        "message":
        "Life Admin Autopilot API is running!"
    }


# ==========================================
# Upload + AI analysis
# ==========================================

@app.post("/upload")
async def upload_file(
    file: UploadFile = File(...)
):

    validate_file(file)


    # Create safe filename
    safe_filename = os.path.basename(
        file.filename
    )

    file_path = os.path.join(
        UPLOAD_FOLDER,
        safe_filename
    )


    # Save file
    with open(
        file_path,
        "wb"
    ) as buffer:

        shutil.copyfileobj(
            file.file,
            buffer
        )


    # --------------------------------------
    # Duplicate document detection
    # --------------------------------------

    new_hash = calculate_hash(
        file_path
    )

    connection = get_connection()

    previous_sources = connection.execute(
        """
        SELECT source
        FROM tasks
        WHERE source IS NOT NULL
        """
    ).fetchall()


    # Filename-based duplicate check
    filename_duplicate = any(
        row["source"] == safe_filename
        for row in previous_sources
    )


    # --------------------------------------
    # Gemini
    # --------------------------------------

    try:

        result = analyze_document(
            file_path,
            file.content_type
        )

    except Exception as error:

        connection.close()

        raise HTTPException(
            status_code=500,
            detail=f"AI analysis failed: {error}"
        )


    saved_tasks = []
    duplicate_tasks = []


    # --------------------------------------
    # Save extracted tasks
    # --------------------------------------

    for task in result.get("tasks", []):

        task_name = task.get(
            "task",
            ""
        )

        deadline = task.get(
            "deadline"
        )

        category = task.get(
            "category",
            "Other"
        )

        # ----------------------------------
        # Similar task detection
        # ----------------------------------

        existing = connection.execute(
            """
            SELECT *
            FROM tasks
            WHERE LOWER(task) = LOWER(?)
            AND status != 'Completed'
            """,
            (task_name,)
        ).fetchone()


        if existing:

            duplicate_tasks.append(
                dict(existing)
            )

            continue


        cursor = connection.execute(
            """
            INSERT INTO tasks (

                task,
                description,
                deadline,
                date,
                time,
                location,
                amount,
                category,
                priority,
                urgency,
                confidence,
                source

            )

            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,

            (
                task_name,
                task.get("description"),
                deadline,
                task.get("date"),
                task.get("time"),
                task.get("location"),
                task.get("amount"),
                category,
                task.get("priority", "Medium"),
                task.get("urgency", "Medium"),
                task.get("confidence", 0.8),
                safe_filename
            )
        )


        saved_tasks.append({
            "id": cursor.lastrowid,
            **task
        })


    connection.commit()
    connection.close()


    return {

        "message":
        "Document analyzed successfully.",

        "filename":
        safe_filename,

        "duplicate_document":
        filename_duplicate,

        "duplicate_tasks":
        duplicate_tasks,

        "tasks":
        saved_tasks
    }


# ==========================================
# Get all tasks
# ==========================================

@app.get("/tasks")
def get_tasks():

    connection = get_connection()

    rows = connection.execute(
        """
        SELECT *
        FROM tasks
        ORDER BY
            CASE priority
                WHEN 'High' THEN 1
                WHEN 'Medium' THEN 2
                ELSE 3
            END,
            deadline ASC
        """
    ).fetchall()

    connection.close()

    return {
        "tasks": [
            dict(row)
            for row in rows
        ]
    }


# ==========================================
# Dashboard
# ==========================================

@app.get("/dashboard")
def dashboard():

    connection = get_connection()

    rows = connection.execute(
        """
        SELECT *
        FROM tasks
        WHERE status != 'Completed'
        """
    ).fetchall()

    connection.close()


    today = datetime.now().date()

    today_tasks = []
    upcoming_tasks = []
    overdue_tasks = []
    no_date_tasks = []


    for row in rows:

        task = dict(row)

        task_date = parse_date(
            task.get("deadline")
        )

        if not task_date:

            task_date = parse_date(
                task.get("date")
            )


        if task_date is None:

            task["status"] = "No Date"

            no_date_tasks.append(task)


        elif task_date == today:

            task["status"] = "Today"

            today_tasks.append(task)


        elif task_date > today:

            task["status"] = "Upcoming"

            upcoming_tasks.append(task)


        else:

            task["status"] = "Overdue"

            overdue_tasks.append(task)


    return {

        "today": today_tasks,

        "upcoming": upcoming_tasks,

        "overdue": overdue_tasks,

        "no_date": no_date_tasks,

        "counts": {

            "today":
            len(today_tasks),

            "upcoming":
            len(upcoming_tasks),

            "overdue":
            len(overdue_tasks),

            "no_date":
            len(no_date_tasks)
        }
    }


# ==========================================
# Complete
# ==========================================

@app.patch(
    "/tasks/{task_id}/complete"
)
def complete_task(task_id: int):

    connection = get_connection()

    cursor = connection.execute(
        """
        UPDATE tasks
        SET status = 'Completed'
        WHERE id = ?
        """,
        (task_id,)
    )

    connection.commit()
    connection.close()


    if cursor.rowcount == 0:

        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )


    return {
        "message":
        "Task completed successfully"
    }


# ==========================================
# Delete
# ==========================================

@app.delete(
    "/tasks/{task_id}"
)
def delete_task(task_id: int):

    connection = get_connection()

    cursor = connection.execute(
        """
        DELETE FROM tasks
        WHERE id = ?
        """,
        (task_id,)
    )

    connection.commit()
    connection.close()


    if cursor.rowcount == 0:

        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )


    return {
        "message":
        "Task deleted successfully"
    }


# ==========================================
# Edit
# ==========================================

@app.put(
    "/tasks/{task_id}"
)
def edit_task(
    task_id: int,
    task: str,
    description: str = "",
    deadline: str = "",
    date: str = "",
    time: str = "",
    location: str = "",
    amount: str = "",
    category: str = "Other",
    priority: str = "Medium",
    urgency: str = "Medium"
):

    connection = get_connection()

    cursor = connection.execute(
        """
        UPDATE tasks

        SET
            task = ?,
            description = ?,
            deadline = ?,
            date = ?,
            time = ?,
            location = ?,
            amount = ?,
            category = ?,
            priority = ?,
            urgency = ?

        WHERE id = ?
        """,

        (
            task,
            description,
            deadline,
            date,
            time,
            location,
            amount,
            category,
            priority,
            urgency,
            task_id
        )
    )

    connection.commit()
    connection.close()


    if cursor.rowcount == 0:

        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )


    return {
        "message":
        "Task updated successfully"
    }


# ==========================================
# Daily AI summary
# ==========================================

@app.get("/daily-summary")
def daily_summary():

    connection = get_connection()

    rows = connection.execute(
        """
        SELECT *
        FROM tasks
        WHERE status != 'Completed'
        """
    ).fetchall()

    connection.close()


    tasks = [
        dict(row)
        for row in rows
    ]


    today = datetime.now().date()


    relevant_tasks = []


    for task in tasks:

        task_date = parse_date(
            task.get("deadline")
        )

        if (
            task_date is None
            or task_date <= today
        ):

            relevant_tasks.append(task)


    try:

        summary = generate_daily_summary(
            relevant_tasks
        )

    except Exception as error:

        return {
            "summary":
            "Unable to generate AI summary.",

            "top_priority":
            "",

            "recommendation":
            "",

            "error":
            str(error)
        }


    return summary