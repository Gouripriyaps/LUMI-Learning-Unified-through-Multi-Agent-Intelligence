"""
LUMI Consent Manager
Manages student consent for data storage and processing.
"""

import logging
from datetime import datetime, timezone
from typing import Optional, Dict, List
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from backend.database.models import ConsentRecord

logger = logging.getLogger("lumi.security.consent")

# Data categories that require consent
DATA_CATEGORIES = {
    "personal_info": "Personal information (name, preferences)",
    "study_data": "Study history, quiz scores, and progress",
    "wellness_data": "Wellness data (sleep, nutrition, mood)",
    "file_uploads": "Uploaded documents and notes",
}


class ConsentManager:
    """Manages student consent for data categories."""

    def __init__(self, db_session: AsyncSession):
        self.db = db_session

    async def get_consent_status(self, user_id: str) -> Dict[str, bool]:
        """Get consent status for all data categories."""
        result = await self.db.execute(
            select(ConsentRecord).where(ConsentRecord.user_id == user_id)
        )
        records = result.scalars().all()

        status = {cat: False for cat in DATA_CATEGORIES}
        for record in records:
            if record.data_category in status and record.consent_given:
                if record.revoked_at is None:
                    status[record.data_category] = True

        return status

    async def grant_consent(
        self,
        user_id: str,
        data_category: str,
        ip_address: str = "",
    ) -> bool:
        """Record consent for a data category."""
        if data_category not in DATA_CATEGORIES:
            logger.warning(f"Unknown data category: {data_category}")
            return False

        # Check for existing record
        result = await self.db.execute(
            select(ConsentRecord).where(
                ConsentRecord.user_id == user_id,
                ConsentRecord.data_category == data_category,
            )
        )
        existing = result.scalar_one_or_none()

        now = datetime.now(timezone.utc)
        if existing:
            existing.consent_given = True
            existing.given_at = now
            existing.revoked_at = None
            existing.ip_address = ip_address
        else:
            record = ConsentRecord(
                user_id=user_id,
                data_category=data_category,
                consent_given=True,
                given_at=now,
                ip_address=ip_address,
            )
            self.db.add(record)

        await self.db.flush()
        logger.info(f"✅ Consent granted: user={user_id}, category={data_category}")
        return True

    async def revoke_consent(self, user_id: str, data_category: str) -> bool:
        """Revoke consent for a data category."""
        result = await self.db.execute(
            select(ConsentRecord).where(
                ConsentRecord.user_id == user_id,
                ConsentRecord.data_category == data_category,
            )
        )
        existing = result.scalar_one_or_none()

        if existing:
            existing.consent_given = False
            existing.revoked_at = datetime.now(timezone.utc)
            await self.db.flush()
            logger.info(f"🚫 Consent revoked: user={user_id}, category={data_category}")
            return True

        return False

    async def has_consent(self, user_id: str, data_category: str) -> bool:
        """Check if user has given consent for a specific category."""
        status = await self.get_consent_status(user_id)
        return status.get(data_category, False)

    @staticmethod
    def get_consent_prompt() -> str:
        """Get the consent request message to show students."""
        lines = [
            "🔒 **Privacy & Data Consent**\n",
            "Hi! Before we get started, I'd like to ask your permission to store some data to personalize your experience:\n",
        ]
        for cat, desc in DATA_CATEGORIES.items():
            lines.append(f"  • **{desc}**")
        lines.append(
            "\nYour data stays private and is never shared. You can revoke consent anytime by saying 'manage my privacy settings'."
        )
        lines.append("\nType **'I agree'** to continue, or **'skip'** to use LUMI without data storage.")
        return "\n".join(lines)
