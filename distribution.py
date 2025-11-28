from sqlalchemy.orm import Session
import random
import models, crud
from typing import Optional, List

def pick_operator_for_source(db: Session, source: models.Source) -> Optional[models.Operator]:

    os_list = crud.get_operator_sources_for_source(db, source)
    candidates = []
    weights = []
    for os in os_list:
        op = db.query(models.Operator).filter_by(id=os.operator_id).first()
        if not op:
            continue
        load = crud.operator_active_load(db, op)
        if not op.active:
            continue
        if load >= op.max_active_leads:
            continue
        if os.weight <= 0:
            continue
        candidates.append(op)
        weights.append(os.weight)

    if not candidates:
        return None

    chosen = random.choices(candidates, weights=weights, k=1)[0]
    if crud.operator_active_load(db, chosen) >= chosen.max_active_leads:
        try:
            idx = candidates.index(chosen)
            candidates.pop(idx)
            weights.pop(idx)
            if not candidates:
                return None
            chosen = random.choices(candidates, weights=weights, k=1)[0]
        except ValueError:
            return None
    return chosen
