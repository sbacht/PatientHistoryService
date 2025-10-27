from fastcrud import FastCRUD

from ..models.interaction import Interaction
from ..schemas.interaction import InteractionCreateInternal, InteractionUpdate, InteractionUpdateInternal, InteractionDelete, InteractionRead

CRUDInteraction = FastCRUD[Interaction, InteractionCreateInternal, InteractionUpdate, InteractionUpdateInternal, InteractionDelete, InteractionRead]
crud_interactions = CRUDInteraction(Interaction)

