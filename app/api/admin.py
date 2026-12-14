# app/api/admin.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import User, UserRole
from app.api.deps import require_staff_or_admin, require_admin
from app.schemas.schemas import RegisterRequest, RoleUpdateRequest
from app.core.security import get_password_hash

router = APIRouter(prefix="/admin", tags=["Admin & Staff"])


@router.get("/users")
def get_users_list(skip: int = 0, limit: int = 100, db: Session = Depends(get_db),
                   current_user: User = Depends(require_staff_or_admin)):
    """
    Staff: Can only see normal users.
    Admin: Can see everyone.
    """
    query = db.query(User)

    if current_user.role == UserRole.staff:
        # Staff only sees normal users
        query = query.filter(User.role == UserRole.user)

    users = query.offset(skip).limit(limit).all()
    return [
        {
            "id": u.id,
            "username": u.username,
            "email": u.email,
            "role": u.role,
            "is_blocked": u.is_blocked,
            "isBlocked": u.is_blocked,
            "createdAt": u.created_at,
        }
        for u in users
    ]


@router.patch("/users/{user_id}/block")
def toggle_block_user(user_id: int, db: Session = Depends(get_db),
                      current_user: User = Depends(require_staff_or_admin)):
    """Staff/Admin: Block or unblock users based on hierarchy."""
    target_user = db.query(User).filter(User.id == user_id).first()
    if not target_user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    # Validation 1: Staff can only block normal users
    if current_user.role == UserRole.staff and target_user.role != UserRole.user:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Staff can only block normal users.")

    # Validation 2: Admins cannot block other Admins
    if current_user.role == UserRole.admin and target_user.role == UserRole.admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admins cannot block other admins.")

    target_user.is_blocked = not target_user.is_blocked
    db.commit()

    state = "blocked" if target_user.is_blocked else "unblocked"
    return {
        "message": f"User {target_user.email} successfully {state}",
        "isBlocked": target_user.is_blocked,
    }


@router.post("/staff", status_code=status.HTTP_201_CREATED)
def create_staff_account(request: RegisterRequest, db: Session = Depends(get_db),
                         current_user: User = Depends(require_admin)):
    """ADMIN ONLY: Create a new staff account directly."""
    existing_user = db.query(User).filter(User.email == request.email).first()
    if existing_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")

    new_staff = User(
        username=request.username,
        email=request.email,
        password=get_password_hash(request.password),
        role=UserRole.staff
    )
    db.add(new_staff)
    db.commit()
    db.refresh(new_staff)
    return {"message": "Staff account created successfully", "user_id": new_staff.id}


@router.patch("/users/{user_id}/role")
def change_user_role(user_id: int, request: RoleUpdateRequest, db: Session = Depends(get_db),
                     current_user: User = Depends(require_admin)):
    """ADMIN ONLY: Promote a user to staff, or demote staff to user."""
    target_user = db.query(User).filter(User.id == user_id).first()

    if not target_user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    if target_user.role == UserRole.admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Cannot alter another admin's role")

    target_user.role = request.role
    db.commit()

    return {"message": f"User role updated to {request.role}"}