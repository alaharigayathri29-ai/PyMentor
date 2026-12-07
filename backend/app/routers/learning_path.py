from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.models import LearningPath, Topic, StudentKnowledge, User
from app.routers.auth import get_current_user
from app.curriculum.polyglot_curriculum import POLYGLOT_CURRICULUM
from app.curriculum.lesson_7page_builder import build_7_page_lesson

router = APIRouter(prefix="/api/learning-path", tags=["learning-path"])


@router.get("/")
def get_learning_path(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    lp = db.query(LearningPath).filter(LearningPath.user_id == current_user.id).first()
    if not lp:
        from app.services import progress_service
        lp = progress_service.create_learning_path(db, current_user.id, "beginner", {})

    knowledge_map = {
        k.topic_id: k
        for k in db.query(StudentKnowledge)
        .filter(StudentKnowledge.user_id == current_user.id)
        .all()
    }

    all_topics = db.query(Topic).order_by(Topic.order).all()
    path_ids = set(lp.topic_order or [])

    path_topics = [
        {
            "topic_id": t.id,
            "name": t.name,
            "slug": t.slug,
            "description": t.description,
            "difficulty": t.difficulty,
            "icon": t.icon,
            "order": t.order,
            "status": knowledge_map[t.id].status if t.id in knowledge_map else "locked",
            "mastery_score": round(knowledge_map[t.id].mastery_score, 1) if t.id in knowledge_map else 0.0,
            "attempts": knowledge_map[t.id].attempts if t.id in knowledge_map else 0,
            "is_current": t.id == lp.current_topic_id,
        }
        for t in all_topics
        if t.id in path_ids
    ]

    return {
        "has_path": True,
        "skill_level": lp.skill_level,
        "current_topic_id": lp.current_topic_id,
        "topics": path_topics,
    }


@router.post("/set-topic/{topic_id}")
def set_current_topic(
    topic_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    lp = db.query(LearningPath).filter(LearningPath.user_id == current_user.id).first()
    if not lp:
        raise HTTPException(status_code=404, detail="No learning path found")

    if topic_id not in (lp.topic_order or []):
        raise HTTPException(status_code=400, detail="Topic not in your learning path")

    k = (
        db.query(StudentKnowledge)
        .filter(StudentKnowledge.user_id == current_user.id, StudentKnowledge.topic_id == topic_id)
        .first()
    )
    if k and k.status == "locked":
        raise HTTPException(status_code=400, detail="Topic is still locked. Complete previous topics first.")

    lp.current_topic_id = topic_id
    db.commit()
    return {"success": True, "current_topic_id": topic_id}


@router.get("/curriculum")
def get_curriculum(
    course: Optional[str] = Query("python", description="Language course: python, c, cpp, java"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve all 7 curriculum modules, structured topics, and student mastery for the specified course."""
    normalized_course = (course or "python").lower().strip()
    if normalized_course in ("c", "cpp", "c++", "java"):
        lang_key = "cpp" if normalized_course in ("cpp", "c++") else normalized_course
        modules = POLYGLOT_CURRICULUM.get(lang_key, [])
        return {
            "course": lang_key,
            "skill_level": "intermediate",
            "current_topic_id": modules[0]["topics"][0]["id"] if modules and modules[0].get("topics") else None,
            "modules": modules,
        }

    lp = db.query(LearningPath).filter(LearningPath.user_id == current_user.id).first()
    if not lp:
        # Auto-initialize baseline beginner path for new student
        from app.services import progress_service
        lp = progress_service.create_learning_path(db, current_user.id, "beginner", {})

    path_ids = set(lp.topic_order or []) if lp else set()

    knowledge_map = {
        k.topic_id: k
        for k in db.query(StudentKnowledge).filter(StudentKnowledge.user_id == current_user.id).all()
    }

    all_topics = db.query(Topic).order_by(Topic.module_number, Topic.order).all()

    # Ensure strictly Python curriculum topics are included & auto-sync all 21 if needed
    python_slugs = set()
    try:
        from app.curriculum_data import CURRICULUM_MODULES
        python_slugs = {top["slug"] for m in CURRICULUM_MODULES for top in m.get("topics", [])}
        existing_py_slugs = {t.slug for t in all_topics if t.slug in python_slugs}
        if len(existing_py_slugs) < len(python_slugs):
            from app.seed_data import sync_curriculum_data
            sync_curriculum_data(db)
            all_topics = db.query(Topic).order_by(Topic.module_number, Topic.order).all()
    except Exception as sync_err:
        print(f"[CURRICULUM] Sync notice: {sync_err}")

    if python_slugs:
        all_topics = [t for t in all_topics if t.slug in python_slugs]

    # Group by module number
    modules_dict = {}
    for t in all_topics:
        m_num = t.module_number or 1
        m_name = t.module_name or f"Module {m_num}"
        if m_num not in modules_dict:
            modules_dict[m_num] = {
                "module_number": m_num,
                "module_name": m_name,
                "topics": [],
            }
        
        k = knowledge_map.get(t.id)
        raw_status = k.status if k else "available"
        # Allow students to open and study all reading materials freely
        effective_status = "available" if raw_status == "locked" else raw_status
        modules_dict[m_num]["topics"].append({
            "id": t.id,
            "name": t.name,
            "slug": t.slug,
            "description": t.description,
            "difficulty": t.difficulty,
            "icon": t.icon,
            "order": t.order,
            "subtopics": t.subtopics or [],
            "learning_objectives": t.learning_objectives or [],
            "status": effective_status,
            "mastery_score": round(k.mastery_score, 1) if k else 0.0,
            "lesson_completed": k.lesson_completed if k else False,
            "in_path": t.id in path_ids,
            "is_current": lp and t.id == lp.current_topic_id,
        })

    return {
        "course": "python",
        "skill_level": lp.skill_level if lp else "beginner",
        "current_topic_id": lp.current_topic_id if lp else None,
        "modules": sorted(modules_dict.values(), key=lambda m: m["module_number"]),
    }


@router.get("/topics/{topic_id}")
def get_topic_lesson(
    topic_id: int,
    course: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve full structured 7-page lesson content, navigation outline, and practice links for a topic."""
    req_course = (course or "").lower().strip()
    if req_course == "c++":
        req_course = "cpp"

    # If user navigated to /lesson.html?course=c|cpp|java without a polyglot ID, start at first topic of that course
    if req_course in ("c", "cpp", "java") and topic_id < 1000:
        first_mods = POLYGLOT_CURRICULUM.get(req_course, [])
        if first_mods and first_mods[0].get("topics"):
            topic_id = first_mods[0]["topics"][0]["id"]

    # Check if this topic belongs to the Polyglot Curriculum (C, C++, Java)
    for lang, modules in POLYGLOT_CURRICULUM.items():
        flat_topics = []
        found_entry = None
        for mod in modules:
            for top in mod.get("topics", []):
                outline_item = {
                    "id": top["id"],
                    "name": top["name"],
                    "slug": top["slug"],
                    "module_number": mod["module_number"],
                    "module_name": mod["module_name"],
                    "difficulty": top.get("difficulty", "intermediate"),
                    "icon": top.get("icon", "💻"),
                }
                flat_topics.append(outline_item)
                if top.get("id") == topic_id or str(top.get("id")) == str(topic_id):
                    found_entry = (mod, top, len(flat_topics) - 1)

        if found_entry:
            mod, top, idx = found_entry
            enriched_lc = build_7_page_lesson(top, course=lang)
            prev_top = flat_topics[idx - 1] if idx > 0 else None
            next_top = flat_topics[idx + 1] if idx + 1 < len(flat_topics) else None
            return {
                "id": top["id"],
                "name": top["name"],
                "slug": top["slug"],
                "course": lang,
                "description": top.get("subtopics", ["Systems Engineering"])[0] if top.get("subtopics") else top["name"],
                "difficulty": top.get("difficulty", "intermediate"),
                "icon": top.get("icon", "💻"),
                "module_number": mod["module_number"],
                "module_name": mod["module_name"],
                "subtopics": top.get("subtopics", []),
                "learning_objectives": top.get("learning_objectives", []),
                "lesson_content": enriched_lc,
                "course_topics": flat_topics,
                "prev_topic": prev_top,
                "next_topic": next_top,
                "status": "available",
                "mastery_score": 0.0,
                "lesson_completed": False,
                "practice_problems": [
                    {
                        "id": top["id"] * 10 + 1,
                        "title": f"{top['name']} - Core Lab Exercise",
                        "difficulty": top.get("difficulty", "medium"),
                        "description": f"Write an idiomatic {lang.upper()} program solving core systems constraints in {top['name']}.",
                    }
                ],
            }

    t = db.query(Topic).filter(Topic.id == topic_id).first()
    if not t:
        raise HTTPException(status_code=404, detail="Topic not found")

    k = (
        db.query(StudentKnowledge)
        .filter(StudentKnowledge.user_id == current_user.id, StudentKnowledge.topic_id == topic_id)
        .first()
    )

    from app.models.models import PracticeProblem
    problems = (
        db.query(PracticeProblem)
        .filter(PracticeProblem.topic_id == topic_id)
        .all()
    )

    lesson_data = dict(t.lesson_content or {})
    matched_topic_dict = {
        "name": t.name,
        "slug": t.slug,
        "subtopics": t.subtopics or [],
        "learning_objectives": t.learning_objectives or [],
        "lesson_content": lesson_data,
    }
    try:
        from app.curriculum_data import CURRICULUM_MODULES
        for mod in CURRICULUM_MODULES:
            for top in mod.get("topics", []):
                if top.get("slug") == t.slug:
                    matched_topic_dict["subtopics"] = top.get("subtopics") or matched_topic_dict["subtopics"]
                    matched_topic_dict["learning_objectives"] = top.get("learning_objectives") or matched_topic_dict["learning_objectives"]
                    if top.get("lesson_content"):
                        matched_topic_dict["lesson_content"] = {**lesson_data, **top["lesson_content"]}
                    break
    except Exception:
        pass

    enriched_python_lc = build_7_page_lesson(matched_topic_dict, course="python")

    all_py_topics = db.query(Topic).order_by(Topic.module_number, Topic.order).all()
    try:
        from app.curriculum_data import CURRICULUM_MODULES
        py_slugs = {top["slug"] for m in CURRICULUM_MODULES for top in m.get("topics", [])}
        all_py_topics = [pt for pt in all_py_topics if pt.slug in py_slugs]
    except Exception:
        pass
    py_outline = [
        {
            "id": pt.id,
            "name": pt.name,
            "slug": pt.slug,
            "module_number": pt.module_number or 1,
            "module_name": pt.module_name or "Module",
            "difficulty": pt.difficulty or "beginner",
            "icon": pt.icon or "📚",
        }
        for pt in all_py_topics
    ]
    cur_idx = next((i for i, item in enumerate(py_outline) if item["id"] == t.id), 0)
    prev_py = py_outline[cur_idx - 1] if cur_idx > 0 else None
    next_py = py_outline[cur_idx + 1] if cur_idx + 1 < len(py_outline) else None

    return {
        "id": t.id,
        "name": t.name,
        "slug": t.slug,
        "course": "python",
        "description": t.description,
        "difficulty": t.difficulty,
        "icon": t.icon,
        "module_number": t.module_number,
        "module_name": t.module_name,
        "subtopics": matched_topic_dict["subtopics"],
        "learning_objectives": matched_topic_dict["learning_objectives"],
        "lesson_content": enriched_python_lc,
        "course_topics": py_outline,
        "prev_topic": prev_py,
        "next_topic": next_py,
        "status": "available" if (not k or k.status == "locked") else k.status,
        "mastery_score": round(k.mastery_score, 1) if k else 0.0,
        "lesson_completed": k.lesson_completed if k else False,
        "practice_problems": [
            {
                "id": p.id,
                "title": p.title,
                "difficulty": p.difficulty,
                "description": p.description,
            }
            for p in problems
        ],
    }


@router.post("/topics/{topic_id}/complete-lesson")
def complete_topic_lesson(
    topic_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Mark lesson study complete and update progression status."""
    # Polyglot C / C++ / Java virtual topic IDs (>= 1000) are not stored in SQL `topics` FK table
    if topic_id >= 1000 or not db.query(Topic).filter(Topic.id == topic_id).first():
        return {
            "success": True,
            "topic_id": topic_id,
            "status": "completed",
            "mastery_score": 100.0,
            "lesson_completed": True,
        }

    k = (
        db.query(StudentKnowledge)
        .filter(StudentKnowledge.user_id == current_user.id, StudentKnowledge.topic_id == topic_id)
        .first()
    )
    if not k:
        k = StudentKnowledge(
            user_id=current_user.id,
            topic_id=topic_id,
            mastery_score=40.0,
            status="in_progress",
            lesson_completed=True,
        )
        db.add(k)
    else:
        k.lesson_completed = True
        k.mastery_score = max(k.mastery_score or 0.0, 40.0)
        if k.status == "locked":
            k.status = "available"
        if k.status == "available":
            k.status = "in_progress"

    db.commit()
    return {
        "success": True,
        "topic_id": topic_id,
        "status": k.status,
        "mastery_score": k.mastery_score,
        "lesson_completed": True,
    }
