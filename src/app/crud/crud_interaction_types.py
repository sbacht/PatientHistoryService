from fastcrud import FastCRUD

from ..models.interaction_type import InteractionType
from ..schemas.interaction_type import InteractionTypeCreateInternal, InteractionTypeUpdate, InteractionTypeUpdateInternal, InteractionTypeRead

# Note: InteractionType doesn't have a Delete schema, so we use dict as placeholder
CRUDInteractionType = FastCRUD[InteractionType, InteractionTypeCreateInternal, InteractionTypeUpdate, InteractionTypeUpdateInternal, dict, InteractionTypeRead]
crud_interaction_types = CRUDInteractionType(InteractionType)

