from django.conf import settings
from django.db import models

from accounts.models import AgentProfile, OwnerProfile
from organizations.models import Branch


class PartnershipStatus(models.TextChoices):
    REQUESTED = 'requested', 'Запрошено'
    APPROVED = 'approved', 'Одобрено'
    REJECTED = 'rejected', 'Отклонено'
    REVOKED = 'revoked', 'Отозвано'


class AgentOwnerPartnership(models.Model):
    """Доступ агента к объектам владельца."""

    agent = models.ForeignKey(
        AgentProfile,
        on_delete=models.CASCADE,
        related_name='partnerships',
        verbose_name='Агент',
    )
    owner = models.ForeignKey(
        OwnerProfile,
        on_delete=models.CASCADE,
        related_name='agent_partnerships',
        verbose_name='Владелец',
    )
    status = models.CharField(
        'Статус',
        max_length=16,
        choices=PartnershipStatus.choices,
        default=PartnershipStatus.REQUESTED,
    )
    agent_commission_percent = models.DecimalField(
        'Комиссия агента (%)',
        max_digits=5,
        decimal_places=2,
        default=0,
        help_text='Доля агента от сделки, выплачивается владельцем.',
    )
    approved_at = models.DateTimeField('Одобрено', null=True, blank=True)
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_partnerships',
        verbose_name='Одобрил',
    )
    notes = models.TextField('Заметки', blank=True)
    created_at = models.DateTimeField('Создано', auto_now_add=True)
    updated_at = models.DateTimeField('Обновлено', auto_now=True)

    class Meta:
        verbose_name = 'Партнёрство агент-владелец'
        verbose_name_plural = 'Партнёрства агент-владелец'
        unique_together = [('agent', 'owner')]

    def __str__(self):
        return f'{self.agent} ↔ {self.owner} ({self.get_status_display()})'


class AgentBranchAccess(models.Model):
    partnership = models.ForeignKey(
        AgentOwnerPartnership,
        on_delete=models.CASCADE,
        related_name='branch_access',
        verbose_name='Партнёрство',
    )
    branch = models.ForeignKey(
        Branch,
        on_delete=models.CASCADE,
        related_name='agent_access',
        verbose_name='Филиал',
    )

    class Meta:
        verbose_name = 'Доступ агента к филиалу'
        verbose_name_plural = 'Доступы агентов к филиалам'
        unique_together = [('partnership', 'branch')]

    def __str__(self):
        return f'{self.partnership.agent} → {self.branch}'


class InvitationStatus(models.TextChoices):
    PENDING = 'pending', 'Ожидает'
    ACCEPTED = 'accepted', 'Принято'
    DECLINED = 'declined', 'Отклонено'
    EXPIRED = 'expired', 'Истекло'


class AgentInvitation(models.Model):
    owner = models.ForeignKey(
        OwnerProfile,
        on_delete=models.CASCADE,
        related_name='agent_invitations',
        verbose_name='Владелец',
    )
    agent = models.ForeignKey(
        AgentProfile,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='invitations',
        verbose_name='Агент',
    )
    agent_email = models.EmailField('Email агента', blank=True)
    status = models.CharField(
        'Статус',
        max_length=16,
        choices=InvitationStatus.choices,
        default=InvitationStatus.PENDING,
    )
    message = models.TextField('Сообщение', blank=True)
    created_at = models.DateTimeField('Создано', auto_now_add=True)

    class Meta:
        verbose_name = 'Приглашение агенту'
        verbose_name_plural = 'Приглашения агентам'

    def __str__(self):
        return f'{self.owner} → {self.agent or self.agent_email}'


class CatalogTarget(models.TextChoices):
    AGENTS = 'agents', 'Каталог агентов'
    OWNERS = 'owners', 'Каталог владельцев'


class PaidCatalogAccess(models.Model):
    """Платный доступ к каталогу (маркетплейс B2B)."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='paid_catalog_access',
        verbose_name='Пользователь',
    )
    target = models.CharField('Каталог', max_length=16, choices=CatalogTarget.choices)
    paid_until = models.DateTimeField('Оплачено до')
    amount = models.DecimalField('Сумма', max_digits=10, decimal_places=2)
    created_at = models.DateTimeField('Создано', auto_now_add=True)

    class Meta:
        verbose_name = 'Платный доступ к каталогу'
        verbose_name_plural = 'Платные доступы к каталогам'

    def __str__(self):
        return f'{self.user} — {self.get_target_display()} до {self.paid_until}'
