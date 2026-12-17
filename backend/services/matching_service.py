import math
from database import query_all


def haversine_km(lat1, lon1, lat2, lon2):
    """Calculate distance in kilometers between two coordinates."""
    if None in (lat1, lon1, lat2, lon2):
        return 5.0
    r = 6371.0
    phi1, phi2 = math.radians(float(lat1)), math.radians(float(lat2))
    d_phi = math.radians(float(lat2) - float(lat1))
    d_lam = math.radians(float(lon2) - float(lon1))
    a = math.sin(d_phi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(d_lam / 2) ** 2
    return round(2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a)), 2)


def find_matching_workers(category=None, required_skill=None, customer_lat=12.9716, customer_lon=77.5946, limit=10):
    """
    SmartSkill Weighted Rule-Based Matching Engine
    Weights (Total 100):
      - Category match: 30
      - Skill match: 25
      - Verification status: 15
      - Availability: 10
      - Proximity (distance): 10
      - Customer rating: 5
      - Experience years: 5
    """
    workers = query_all(
        """
        SELECT
            w.worker_id, w.user_id, u.full_name, u.city, u.latitude, u.longitude,
            w.bio, w.experience_years, w.service_categories, w.service_location,
            w.availability_status, w.verification_status, w.profile_photo,
            w.hourly_rate, w.rating_avg, w.total_reviews, w.completed_jobs
        FROM workers w
        JOIN users u ON w.user_id = u.user_id
        WHERE u.is_active = TRUE
        """
    )

    skills_rows = query_all("SELECT worker_id, skill_name, proficiency_level FROM worker_skills")
    skills_by_worker = {}
    for row in skills_rows:
        skills_by_worker.setdefault(row["worker_id"], []).append(row)

    ranked = []
    cat_lower = (category or "").strip().lower()
    skill_lower = (required_skill or "").strip().lower()

    for w in workers:
        w_skills = skills_by_worker.get(w["worker_id"], [])
        w_cats_lower = (w["service_categories"] or "").lower()

        # 1. Category score (30)
        if not cat_lower:
            cat_score = 20.0
        elif cat_lower in w_cats_lower:
            cat_score = 30.0
        else:
            cat_score = 0.0

        # 2. Skill score (25)
        if not skill_lower:
            skill_score = 18.0 if w_skills else 10.0
        else:
            matched_skill = next(
                (s for s in w_skills if skill_lower in s["skill_name"].lower() or s["skill_name"].lower() in skill_lower),
                None,
            )
            if matched_skill:
                prof_bonus = {"expert": 25.0, "intermediate": 21.0, "beginner": 17.0}
                skill_score = prof_bonus.get(matched_skill["proficiency_level"], 20.0)
            else:
                skill_score = 0.0

        # 3. Verification score (15)
        ver_score = 15.0 if w["verification_status"] == "verified" else 0.0

        # 4. Availability score (10)
        avail_map = {"available": 10.0, "busy": 3.0, "offline": 0.0}
        avail_score = avail_map.get(w["availability_status"], 0.0)

        # 5. Distance score (10) - 0 km = 10 pts, >= 20 km = 0 pts
        dist_km = haversine_km(customer_lat, customer_lon, w["latitude"], w["longitude"])
        dist_score = round(max(0.0, 10.0 * (1.0 - min(dist_km, 20.0) / 20.0)), 2)

        # 6. Rating score (5)
        rating_val = float(w["rating_avg"] or 0.0)
        rating_score = round((rating_val / 5.0) * 5.0, 2)

        # 7. Experience score (5) - capped at 10 years
        exp_years = int(w["experience_years"] or 0)
        exp_score = round(min(exp_years, 10) / 10.0 * 5.0, 2)

        total_score = round(cat_score + skill_score + ver_score + avail_score + dist_score + rating_score + exp_score, 1)

        ranked.append(
            {
                "worker_id": w["worker_id"],
                "user_id": w["user_id"],
                "full_name": w["full_name"],
                "city": w["city"],
                "service_categories": w["service_categories"],
                "service_location": w["service_location"],
                "availability_status": w["availability_status"],
                "verification_status": w["verification_status"],
                "profile_photo": w["profile_photo"],
                "hourly_rate": float(w["hourly_rate"]),
                "rating_avg": rating_val,
                "total_reviews": w["total_reviews"],
                "completed_jobs": w["completed_jobs"],
                "experience_years": exp_years,
                "skills": [s["skill_name"] for s in w_skills],
                "distance_km": dist_km,
                "match_score": total_score,
                "score_breakdown": {
                    "category": cat_score,
                    "skill": skill_score,
                    "verification": ver_score,
                    "availability": avail_score,
                    "proximity": dist_score,
                    "rating": rating_score,
                    "experience": exp_score,
                },
            }
        )

    ranked.sort(key=lambda x: (-x["match_score"], x["distance_km"], -x["rating_avg"]))
    return ranked[:limit]
