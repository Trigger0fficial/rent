from django.contrib.auth import authenticate
from django.db import transaction
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken

from payments.models import BalanceTransactionType
from subscriptions.models import BillingPeriod, SubscriptionStatus, UsageMetric

from .models import AgentProfile, OwnerEntityType, OwnerProfile, User


def _normalize_phone(value: str) -> str:
    return ''.join(ch for ch in value if ch.isdigit())


def _validate_phone_format(value: str) -> str:
    phone_digits = _normalize_phone(value)
    if len(phone_digits) != 11 or not phone_digits.startswith('7'):
        raise serializers.ValidationError('Некорректный номер телефона')
    return phone_digits


def _detect_user_role(user: User) -> str:
    if hasattr(user, 'owner_profile'):
        return 'owner'
    if hasattr(user, 'agent_profile'):
        return 'agent'
    return ''


class RegisterSerializer(serializers.Serializer):
    role = serializers.ChoiceField(choices=['owner', 'agent'])
    first_name = serializers.CharField(max_length=150)
    last_name = serializers.CharField(max_length=150)
    middle_name = serializers.CharField(max_length=150, required=False, allow_blank=True)
    birth_date = serializers.DateField()
    phone = serializers.CharField(max_length=20)
    email = serializers.EmailField()
    password = serializers.CharField(min_length=8, write_only=True)
    agree_to_terms = serializers.BooleanField()
    agree_to_personal_data = serializers.BooleanField()

    company_name = serializers.CharField(max_length=255, required=False, allow_blank=True)
    entity_type = serializers.ChoiceField(
        choices=OwnerEntityType.choices,
        required=False,
        allow_blank=True,
    )
    inn = serializers.CharField(max_length=12, required=False, allow_blank=True)
    ogrn = serializers.CharField(max_length=15, required=False, allow_blank=True)
    legal_address = serializers.CharField(required=False, allow_blank=True)
    bank_account = serializers.CharField(max_length=20, required=False, allow_blank=True)
    bank_name = serializers.CharField(max_length=255, required=False, allow_blank=True)
    correspondent_account = serializers.CharField(max_length=20, required=False, allow_blank=True)
    bik = serializers.CharField(max_length=9, required=False, allow_blank=True)

    region = serializers.CharField(max_length=255, required=False, allow_blank=True)
    specialization = serializers.CharField(max_length=255, required=False, allow_blank=True)

    def validate(self, attrs):
        if not attrs.get('agree_to_terms'):
            raise serializers.ValidationError({'agree_to_terms': 'Необходимо принять условия'})
        if not attrs.get('agree_to_personal_data'):
            raise serializers.ValidationError({'agree_to_personal_data': 'Необходимо согласие на обработку данных'})

        phone_digits = _validate_phone_format(attrs['phone'])
        attrs['phone'] = phone_digits

        if User.objects.filter(email=attrs['email']).exists():
            raise serializers.ValidationError({'email': 'Email уже зарегистрирован'})
        if User.objects.filter(phone=attrs['phone']).exists():
            raise serializers.ValidationError({'phone': 'Телефон уже зарегистрирован'})

        role = attrs['role']
        if role == 'owner':
            self._validate_owner(attrs)
        else:
            self._validate_agent(attrs)

        return attrs

    def _validate_owner(self, attrs):
        required = {
            'company_name': 'Укажите название компании',
            'entity_type': 'Выберите тип организации',
            'inn': 'Укажите ИНН',
            'ogrn': 'Укажите ОГРН или ОГРНИП',
            'legal_address': 'Укажите адрес',
            'bank_account': 'Укажите расчётный счёт',
            'bank_name': 'Укажите банк',
            'correspondent_account': 'Укажите корреспондентский счёт',
            'bik': 'Укажите БИК',
        }
        errors = {}
        for field, message in required.items():
            if not str(attrs.get(field, '')).strip():
                errors[field] = message

        entity_type = attrs.get('entity_type')
        inn = attrs.get('inn', '')
        ogrn = attrs.get('ogrn', '')

        if entity_type == OwnerEntityType.LEGAL_ENTITY:
            if inn and len(inn) != 10:
                errors['inn'] = 'ИНН юр. лица — 10 цифр'
            if ogrn and len(ogrn) != 13:
                errors['ogrn'] = 'ОГРН — 13 цифр'
        elif entity_type == OwnerEntityType.IP:
            if inn and len(inn) != 12:
                errors['inn'] = 'ИНН ИП — 12 цифр'
            if ogrn and len(ogrn) != 15:
                errors['ogrn'] = 'ОГРНИП — 15 цифр'

        for field, length in (
            ('bank_account', 20),
            ('correspondent_account', 20),
            ('bik', 9),
        ):
            value = attrs.get(field, '')
            if value and len(value) != length:
                errors[field] = f'Поле должно содержать {length} цифр'

        if errors:
            raise serializers.ValidationError(errors)

    def _validate_agent(self, attrs):
        errors = {}
        if not attrs.get('region'):
            errors['region'] = 'Выберите регион'
        if not attrs.get('specialization'):
            errors['specialization'] = 'Выберите специализацию'
        if errors:
            raise serializers.ValidationError(errors)

    @transaction.atomic
    def create(self, validated_data):
        role = validated_data.pop('role')
        password = validated_data.pop('password')
        validated_data.pop('agree_to_terms')
        validated_data.pop('agree_to_personal_data')
        birth_date = validated_data.pop('birth_date')
        middle_name = validated_data.pop('middle_name', '')

        owner_fields = (
            'company_name', 'entity_type', 'inn', 'ogrn', 'legal_address',
            'bank_account', 'bank_name', 'correspondent_account', 'bik',
        )
        agent_fields = ('region', 'specialization')

        profile_data = {}
        if role == 'owner':
            for field in owner_fields:
                profile_data[field] = validated_data.pop(field, '')
        else:
            for field in agent_fields:
                profile_data[field] = validated_data.pop(field, '')

        email = validated_data['email']
        user = User.objects.create_user(
            username=email,
            email=email,
            password=password,
            first_name=validated_data['first_name'],
            last_name=validated_data['last_name'],
            middle_name=middle_name,
            birth_date=birth_date,
            phone=validated_data['phone'],
        )

        if role == 'owner':
            OwnerProfile.objects.create(user=user, **profile_data)
        else:
            AgentProfile.objects.create(user=user, **profile_data)

        return user


class LoginSerializer(serializers.Serializer):
    phone = serializers.CharField(max_length=20)
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        phone_digits = _validate_phone_format(attrs['phone'])

        try:
            user = User.objects.get(phone=phone_digits)
        except User.DoesNotExist as exc:
            raise serializers.ValidationError({'phone': 'Пользователь не найден'}) from exc

        authenticated = authenticate(username=user.username, password=attrs['password'])
        if not authenticated:
            raise serializers.ValidationError({'password': 'Неверный пароль'})

        role = _detect_user_role(authenticated)
        if not role:
            raise serializers.ValidationError({'detail': 'Профиль пользователя не найден'})

        attrs['user'] = authenticated
        attrs['role'] = role
        return attrs


class OwnerProfileSerializer(serializers.ModelSerializer):
    first_name = serializers.CharField(source='user.first_name', max_length=150)
    last_name = serializers.CharField(source='user.last_name', max_length=150)
    middle_name = serializers.CharField(
        source='user.middle_name',
        max_length=150,
        allow_blank=True,
        required=False,
    )
    birth_date = serializers.DateField(source='user.birth_date')
    phone = serializers.CharField(source='user.phone', max_length=20)
    email = serializers.EmailField(source='user.email')

    class Meta:
        model = OwnerProfile
        fields = (
            'first_name',
            'last_name',
            'middle_name',
            'birth_date',
            'phone',
            'email',
            'company_name',
            'entity_type',
            'inn',
            'ogrn',
            'legal_address',
            'bank_account',
            'bank_name',
            'correspondent_account',
            'bik',
        )

    def validate(self, attrs):
        attrs = super().validate(attrs)
        user_data = attrs.get('user', {})
        phone_digits = _normalize_phone(user_data.get('phone', self.instance.user.phone))
        errors = {}

        if len(phone_digits) != 11 or not phone_digits.startswith('7'):
            errors['phone'] = 'Некорректный номер телефона'
        else:
            user_data['phone'] = phone_digits
            attrs['user'] = user_data

        email = user_data.get('email', self.instance.user.email)
        user_qs = User.objects.exclude(pk=self.instance.user_id)
        if user_qs.filter(email=email).exists():
            errors['email'] = 'Email уже зарегистрирован'
        if user_qs.filter(phone=phone_digits).exists():
            errors['phone'] = 'Телефон уже зарегистрирован'

        required_owner = {
            'company_name': 'Укажите название компании',
            'entity_type': 'Выберите тип организации',
            'inn': 'Укажите ИНН',
            'ogrn': 'Укажите ОГРН или ОГРНИП',
            'legal_address': 'Укажите адрес',
            'bank_account': 'Укажите расчётный счёт',
            'bank_name': 'Укажите банк',
            'correspondent_account': 'Укажите корреспондентский счёт',
            'bik': 'Укажите БИК',
        }
        for field, message in required_owner.items():
            value = attrs.get(field, getattr(self.instance, field, ''))
            if not str(value).strip():
                errors[field] = message

        entity_type = attrs.get('entity_type', self.instance.entity_type)
        inn = attrs.get('inn', self.instance.inn)
        ogrn = attrs.get('ogrn', self.instance.ogrn)

        if entity_type == OwnerEntityType.LEGAL_ENTITY:
            if inn and len(inn) != 10:
                errors['inn'] = 'ИНН юр. лица — 10 цифр'
            if ogrn and len(ogrn) != 13:
                errors['ogrn'] = 'ОГРН — 13 цифр'
        elif entity_type == OwnerEntityType.IP:
            if inn and len(inn) != 12:
                errors['inn'] = 'ИНН ИП — 12 цифр'
            if ogrn and len(ogrn) != 15:
                errors['ogrn'] = 'ОГРНИП — 15 цифр'

        for field, length in (
            ('bank_account', 20),
            ('correspondent_account', 20),
            ('bik', 9),
        ):
            value = attrs.get(field, getattr(self.instance, field, ''))
            if value and (len(value) != length or not value.isdigit()):
                errors[field] = f'Поле должно содержать {length} цифр'

        if inn and not inn.isdigit():
            errors['inn'] = 'Поле должно содержать только цифры'
        if ogrn and not ogrn.isdigit():
            errors['ogrn'] = 'Поле должно содержать только цифры'

        birth_date = user_data.get('birth_date', self.instance.user.birth_date)
        if not birth_date:
            errors['birth_date'] = 'Укажите дату рождения'

        if errors:
            raise serializers.ValidationError(errors)
        return attrs

    def update(self, instance, validated_data):
        user_data = validated_data.pop('user', {})
        user = instance.user

        for field, value in user_data.items():
            setattr(user, field, value)
        if user_data:
            user.save()

        for field, value in validated_data.items():
            setattr(instance, field, value)
        instance.save()
        return instance


class AgentProfileSerializer(serializers.ModelSerializer):
    first_name = serializers.CharField(source='user.first_name', max_length=150)
    last_name = serializers.CharField(source='user.last_name', max_length=150)
    middle_name = serializers.CharField(
        source='user.middle_name',
        max_length=150,
        allow_blank=True,
        required=False,
    )
    birth_date = serializers.DateField(source='user.birth_date')
    phone = serializers.CharField(source='user.phone', max_length=20)
    email = serializers.EmailField(source='user.email')

    class Meta:
        model = AgentProfile
        fields = (
            'first_name',
            'last_name',
            'middle_name',
            'birth_date',
            'phone',
            'email',
            'region',
            'specialization',
            'bio',
        )

    def validate(self, attrs):
        attrs = super().validate(attrs)
        user_data = attrs.get('user', {})
        phone_digits = _normalize_phone(user_data.get('phone', self.instance.user.phone))
        errors = {}

        if len(phone_digits) != 11 or not phone_digits.startswith('7'):
            errors['phone'] = 'Некорректный номер телефона'
        else:
            user_data['phone'] = phone_digits
            attrs['user'] = user_data

        email = user_data.get('email', self.instance.user.email)
        user_qs = User.objects.exclude(pk=self.instance.user_id)
        if user_qs.filter(email=email).exists():
            errors['email'] = 'Email уже зарегистрирован'
        if user_qs.filter(phone=phone_digits).exists():
            errors['phone'] = 'Телефон уже зарегистрирован'

        if not str(attrs.get('region', self.instance.region)).strip():
            errors['region'] = 'Укажите регион работы'
        if not str(attrs.get('specialization', self.instance.specialization)).strip():
            errors['specialization'] = 'Укажите специализацию'

        birth_date = user_data.get('birth_date', self.instance.user.birth_date)
        if not birth_date:
            errors['birth_date'] = 'Укажите дату рождения'

        if errors:
            raise serializers.ValidationError(errors)
        return attrs

    def update(self, instance, validated_data):
        user_data = validated_data.pop('user', {})
        user = instance.user

        for field, value in user_data.items():
            setattr(user, field, value)
        if user_data:
            user.save()

        for field, value in validated_data.items():
            setattr(instance, field, value)
        instance.save()
        return instance


class LoginResponseSerializer(serializers.Serializer):
    message = serializers.CharField()
    token = serializers.CharField()
    refresh_token = serializers.CharField()
    role = serializers.CharField()


class ChangePhoneSerializer(serializers.Serializer):
    phone = serializers.CharField(max_length=20)

    def validate_phone(self, value):
        phone = _validate_phone_format(value)
        user: User = self.context['request'].user
        if User.objects.exclude(pk=user.pk).filter(phone=phone).exists():
            raise serializers.ValidationError('Телефон уже зарегистрирован')
        return phone

    def update_user(self, user: User):
        user.phone = self.validated_data['phone']
        user.save(update_fields=['phone'])


class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, min_length=8)
    new_password_confirm = serializers.CharField(write_only=True, min_length=8)

    def validate(self, attrs):
        user: User = self.context['request'].user

        if not user.check_password(attrs['old_password']):
            raise serializers.ValidationError({'old_password': 'Неверный текущий пароль'})

        if attrs['new_password'] != attrs['new_password_confirm']:
            raise serializers.ValidationError({'new_password_confirm': 'Пароли не совпадают'})

        if attrs['new_password'] == attrs['old_password']:
            raise serializers.ValidationError({'new_password': 'Новый пароль должен отличаться от текущего'})

        try:
            validate_password(attrs['new_password'], user=user)
        except DjangoValidationError as exc:
            raise serializers.ValidationError({'new_password': exc.messages}) from exc
        return attrs

    def update_user(self, user: User):
        user.set_password(self.validated_data['new_password'])
        user.save(update_fields=['password'])


def build_auth_tokens(user: User) -> dict[str, str]:
    role = _detect_user_role(user)
    if not role:
        raise serializers.ValidationError('Профиль пользователя не найден')
    refresh = RefreshToken.for_user(user)
    refresh['role'] = role
    access = str(refresh.access_token)
    refresh_token = str(refresh)
    return {
        'token': access,
        'accessToken': access,
        'refresh_token': refresh_token,
        'refreshToken': refresh_token,
        'role': role,
    }


class OwnerAccountBalanceSerializer(serializers.Serializer):
    available_amount = serializers.DecimalField(max_digits=14, decimal_places=2)
    frozen_amount = serializers.DecimalField(max_digits=14, decimal_places=2)
    currency = serializers.CharField()


class OwnerAccountSubscriptionSerializer(serializers.Serializer):
    plan_name = serializers.CharField()
    status = serializers.ChoiceField(choices=SubscriptionStatus.choices)
    billing_period = serializers.ChoiceField(choices=BillingPeriod.choices)
    current_period_start = serializers.DateTimeField()
    current_period_end = serializers.DateTimeField()
    days_left = serializers.IntegerField(min_value=0)
    price_monthly = serializers.DecimalField(max_digits=10, decimal_places=2)
    price_yearly = serializers.DecimalField(max_digits=10, decimal_places=2)


class OwnerAccountLimitSerializer(serializers.Serializer):
    metric = serializers.ChoiceField(choices=UsageMetric.choices)
    label = serializers.CharField()
    current = serializers.IntegerField(min_value=0)
    limit = serializers.IntegerField(min_value=1, allow_null=True)
    remaining = serializers.IntegerField(min_value=0, allow_null=True)
    progress_percent = serializers.IntegerField(min_value=0, max_value=100)


class OwnerAccountTransactionSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    transaction_type = serializers.ChoiceField(choices=BalanceTransactionType.choices)
    transaction_type_label = serializers.CharField()
    direction = serializers.ChoiceField(choices=['incoming', 'outgoing', 'hold'])
    scope = serializers.ChoiceField(choices=['available', 'frozen'])
    amount = serializers.DecimalField(max_digits=14, decimal_places=2)
    signed_amount = serializers.DecimalField(max_digits=14, decimal_places=2)
    comment = serializers.CharField(allow_blank=True)
    deal_id = serializers.IntegerField(allow_null=True, required=False)
    created_at = serializers.DateTimeField()
    currency = serializers.CharField()


class OwnerAccountListingMetricSerializer(serializers.Serializer):
    listing_id = serializers.IntegerField()
    listing_slug = serializers.CharField()
    listing_title = serializers.CharField()
    orders_count = serializers.IntegerField(min_value=0)
    revenue_amount = serializers.DecimalField(max_digits=14, decimal_places=2)


class OwnerAccountOverviewSerializer(serializers.Serializer):
    owner = serializers.DictField()
    balance = OwnerAccountBalanceSerializer()
    subscription = OwnerAccountSubscriptionSerializer(allow_null=True)
    limits = OwnerAccountLimitSerializer(many=True)
    transactions = OwnerAccountTransactionSerializer(many=True)
    listing_metrics = OwnerAccountListingMetricSerializer(many=True)
    transaction_totals = serializers.DictField()
