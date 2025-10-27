import asyncio
import logging

from sqlalchemy import insert, select

from ..app.core.db.database import AsyncSession, async_engine, local_session
from ..app.models.interaction_type import InteractionType

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# Predefined interaction types
INTERACTION_TYPES = [
    {
        "type_name": "Sprechstunde",
        "description": "Standard consultation/office visit with the patient."
    },
    {
        "type_name": "Hausbesuch",
        "description": "Home visit, typically for immobile or acutely ill patients."
    },
    {
        "type_name": "Laborleistung",
        "description": "Laboratory service/procedure performed (e.g., blood draw, swab)."
    },
    {
        "type_name": "Befundbesprechung",
        "description": "Discussion of lab results or imaging findings."
    },
    {
        "type_name": "Telefonkonsultation",
        "description": "Consultation conducted via telephone (billable under EBM/GOÄ)."
    },
    {
        "type_name": "Akutbehandlung",
        "description": "Immediate care for an acute illness or injury."
    },
    {
        "type_name": "Verordnung",
        "description": "Prescription or medical order issuance without a full consultation."
    }
]


async def create_interaction_types(session: AsyncSession) -> None:
    """Create all predefined interaction types if they don't exist."""
    try:
        for interaction_type_data in INTERACTION_TYPES:
            # Check if type already exists
            query = select(InteractionType).filter_by(type_name=interaction_type_data["type_name"])
            result = await session.execute(query)
            existing_type = result.scalar_one_or_none()
            
            if existing_type is None:
                # Insert new interaction type
                async with async_engine.connect() as conn:
                    stmt = insert(InteractionType).values(interaction_type_data)
                    await conn.execute(stmt)
                    await conn.commit()
                    logger.info(f"Created interaction type: {interaction_type_data['type_name']}")
            else:
                logger.info(f"Interaction type already exists: {interaction_type_data['type_name']}")
        
        logger.info("All interaction types processed successfully.")
    
    except Exception as e:
        logger.error(f"Error creating interaction types: {e}")
        raise


async def main():
    async with local_session() as session:
        await create_interaction_types(session)


if __name__ == "__main__":
    loop = asyncio.get_event_loop()
    loop.run_until_complete(main())

