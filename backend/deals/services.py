from django.db import transaction

from .models import Deal, DealStatusHistory


def create_deal_status_log(
    *,
    deal: Deal,
    from_status: str,
    to_status: str,
    changed_by=None,
    comment: str = '',
):
    DealStatusHistory.objects.create(
        deal=deal,
        from_status=from_status,
        to_status=to_status,
        changed_by=changed_by,
        comment=comment,
    )


def log_deal_created(*, deal: Deal, changed_by=None, comment: str = ''):
    create_deal_status_log(
        deal=deal,
        from_status='',
        to_status=deal.status,
        changed_by=changed_by,
        comment=comment,
    )


@transaction.atomic
def set_deal_status(
    deal: Deal,
    new_status: str,
    *,
    changed_by=None,
    comment: str = '',
    additional_update_fields: list[str] | None = None,
):
    previous_status = deal.status or ''
    if previous_status == new_status:
        return False

    deal.status = new_status
    update_fields = ['status', 'updated_at']
    if additional_update_fields:
        for field_name in additional_update_fields:
            if field_name not in update_fields:
                update_fields.append(field_name)
    deal.save(update_fields=update_fields)

    create_deal_status_log(
        deal=deal,
        from_status=previous_status,
        to_status=new_status,
        changed_by=changed_by,
        comment=comment,
    )
    return True
