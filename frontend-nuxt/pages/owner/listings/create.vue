<template>
  <section class="listing-create">
    <header class="listing-create__header">
      <NuxtLink to="/owner/listings" class="listing-create__back-link">← Вернуться в каталог</NuxtLink>
    </header>

    <Transition name="listing-create-fade" mode="out-in">
      <section v-if="viewMode === 'choose'" key="choose" class="listing-create__choose">
        <h2>Что хотите добавить?</h2>
        <p>Выберите тип объекта и заполните пошаговую форму.</p>

        <div class="listing-create__cards">
          <button type="button" class="listing-create__kind-card" @click="startCreate('yacht')">
            <span class="listing-create__kind-icon" aria-hidden="true">
              <svg viewBox="0 0 24 24" fill="none">
                <path d="M3 18h18l-3.7 2.2a10 10 0 0 1-10.6 0L3 18Z" />
                <path d="M11 4h2l1.4 8.2L20 15H4l5.1-2.8L11 4Z" />
              </svg>
            </span>
            <strong>Яхты</strong>
            <p>Аренда яхт с сезонностью, условиями бронирования и модерацией.</p>
          </button>

          <button type="button" class="listing-create__kind-card" @click="startCreate('apartment')">
            <span class="listing-create__kind-icon" aria-hidden="true">
              <svg viewBox="0 0 24 24" fill="none">
                <path d="M4 21V5.5L12 2l8 3.5V21" />
                <path d="M8 21v-6h8v6" />
                <path d="M8 8h2M8 11h2M14 8h2M14 11h2" />
              </svg>
            </span>
            <strong>Квартиры</strong>
            <p>Объявления о квартирах с отдельными фото для превью и деталки.</p>
          </button>
        </div>
      </section>

      <section v-else key="form" class="listing-create__form-view">
        <div class="listing-create__top-row">
          <button v-if="!isEditMode" type="button" class="listing-create__ghost-btn" @click="goBackToChoose">
            ← Выбрать другой тип
          </button>
          <span v-else class="listing-create__mode-pill">Режим редактирования</span>
          <span class="listing-create__kind-badge">{{ selectedKind ? kindLabels[selectedKind] : '' }}</span>
        </div>

        <div class="listing-create__steps">
          <button
            v-for="(step, index) in stepTitles"
            :key="step"
            type="button"
            class="listing-create__step"
            :class="{
              'listing-create__step--active': index === currentStep,
              'listing-create__step--completed': index !== currentStep && isStepCompleted(index),
              'listing-create__step--locked': !isStepAccessible(index),
            }"
            :disabled="!isStepAccessible(index)"
            @click="goToStep(index)"
          >
            <span>{{ index !== currentStep && isStepCompleted(index) ? '✓' : index + 1 }}</span>
            <p>{{ step }}</p>
          </button>
        </div>

        <Transition name="listing-step" mode="out-in">
          <article v-if="currentStep === 0" key="step-base" class="listing-create__card">
          <h3>Базовая информация</h3>
          <div class="listing-create__grid">
            <UiField class="listing-create__full" label="Название объекта" required :error="errors.title">
              <UiInput v-model="form.title" :placeholder="titlePlaceholder" />
            </UiField>

            <UiField label="Филиал" required :error="errors.branchId">
              <div class="listing-create__select-add">
                <UiSelect
                  v-model="form.branchId"
                  :options="branchOptions"
                  :placeholder="branchOptions.length ? 'Выберите филиал' : 'Сначала создайте филиал'"
                />
                <button type="button" class="listing-create__plus-btn" aria-label="Создать филиал" @click="openBranchModal">
                  <svg viewBox="0 0 24 24" fill="none">
                    <path d="M12 5v14M5 12h14" />
                  </svg>
                </button>
              </div>
              <p v-if="!branchOptions.length" class="listing-create__field-note">Филиалов пока нет. Создайте первый через кнопку +.</p>
            </UiField>

            <UiField label="Категория" required :error="errors.categoryId">
              <div class="listing-create__select-add">
                <UiSelect
                  v-model="form.categoryId"
                  :options="categoryOptions"
                  :placeholder="categoryOptions.length ? 'Выберите категорию' : 'Сначала создайте категорию'"
                />
                <button type="button" class="listing-create__plus-btn" aria-label="Создать категорию" @click="openCategoryModal">
                  <svg viewBox="0 0 24 24" fill="none">
                    <path d="M12 5v14M5 12h14" />
                  </svg>
                </button>
              </div>
              <p v-if="!categoryOptions.length" class="listing-create__field-note">Категорий пока нет. Создайте первую через кнопку +.</p>
            </UiField>

            <UiField class="listing-create__full" label="Описание">
              <textarea
                v-model.trim="form.description"
                class="listing-create__textarea"
                :placeholder="descriptionPlaceholder"
              />
            </UiField>
          </div>
          </article>

          <article v-else-if="currentStep === 1" key="step-photos" class="listing-create__card">
          <h3>Фотографии</h3>

          <UiField label="Фото для превью (до 5)" required :error="errors.previewPhotos">
            <input ref="previewInputRef" class="listing-create__hidden-file" type="file" accept="image/*" multiple @change="onPreviewFilesPicked">

            <div class="listing-create__upload-card listing-create__upload-card--preview">
              <span class="listing-create__upload-icon">
                <svg viewBox="0 0 24 24" fill="none">
                  <path d="M4 6a2 2 0 0 1 2-2h12l4 4v10a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6Z" />
                  <path d="M14 4v4h4" />
                  <path d="m8 16 2.5-2.5L13 16l2-2 3 3" />
                </svg>
              </span>
              <div>
                <strong>Загрузите фото для карточки в каталоге</strong>
                <p>Изображения отображаются в списке объектов и на плитке превью.</p>
              </div>
              <button type="button" class="listing-create__ghost-btn" @click="openPreviewDialog">Добавить</button>
            </div>

            <div v-if="previewUploads.length" class="listing-create__files">
              <div v-for="item in previewUploads" :key="item.id" class="listing-create__file">
                <span>{{ item.name }}</span>
                <div class="listing-create__file-right">
                  <span>{{ item.percent }}%</span>
                  <button type="button" @click="removePreviewUpload(item.id)">Удалить</button>
                </div>
              </div>
            </div>
          </UiField>

          <UiField>
            <UiCheckbox :model-value="form.usePreviewForDetails" @update:model-value="toggleUsePreviewForDetails">
              Использовать фото превью для детальной галереи
            </UiCheckbox>
          </UiField>

          <UiField label="Фото для деталки (до 15)" :error="errors.detailPhotos">
            <input
              ref="detailInputRef"
              class="listing-create__hidden-file"
              type="file"
              accept="image/*"
              multiple
              :disabled="form.usePreviewForDetails"
              @change="onDetailFilesPicked"
            >

            <div class="listing-create__upload-card" :class="{ 'listing-create__upload-card--disabled': form.usePreviewForDetails }">
              <span class="listing-create__upload-icon">
                <svg viewBox="0 0 24 24" fill="none">
                  <path d="M3 7a2 2 0 0 1 2-2h5l2 2h7a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V7Z" />
                  <path d="m8 15 2.2-2.2L13 15l1.8-1.8L18 16.5" />
                </svg>
              </span>
              <div>
                <strong>Галерея детальной страницы</strong>
                <p v-if="form.usePreviewForDetails">Галерея синхронизируется с фото превью.</p>
                <p v-else>Загрузите дополнительные фото для карточки деталки.</p>
              </div>
              <button type="button" class="listing-create__ghost-btn" :disabled="form.usePreviewForDetails" @click="openDetailDialog">
                Добавить
              </button>
            </div>

            <div v-if="detailUploads.length && !form.usePreviewForDetails" class="listing-create__files">
              <div v-for="item in detailUploads" :key="item.id" class="listing-create__file">
                <span>{{ item.name }}</span>
                <div class="listing-create__file-right">
                  <span>{{ item.percent }}%</span>
                  <button type="button" @click="removeDetailUpload(item.id)">Удалить</button>
                </div>
              </div>
            </div>
          </UiField>
          </article>

          <article v-else-if="currentStep === 2" key="step-booking" class="listing-create__card">
          <h3>Условия бронирования</h3>

          <div class="listing-create__duration-grid">
            <UiField label="Минимальный срок" required :error="errors.minDuration">
              <UiDigitsInput v-model="form.minDurationValue" :max-length="4" placeholder="1" />
              <div class="listing-create__unit-tabs">
                <button
                  v-for="unit in durationUnits"
                  :key="`min-${unit.value}`"
                  type="button"
                  class="listing-create__unit-tab"
                  :class="{ 'listing-create__unit-tab--active': form.minDurationUnit === unit.value }"
                  @click="form.minDurationUnit = unit.value"
                >
                  {{ unit.label }}
                </button>
              </div>
            </UiField>

            <UiField label="Максимальный срок" required :error="errors.maxDuration">
              <UiDigitsInput v-model="form.maxDurationValue" :max-length="4" placeholder="2" />
              <div class="listing-create__unit-tabs">
                <button
                  v-for="unit in durationUnits"
                  :key="`max-${unit.value}`"
                  type="button"
                  class="listing-create__unit-tab"
                  :class="{ 'listing-create__unit-tab--active': form.maxDurationUnit === unit.value }"
                  @click="form.maxDurationUnit = unit.value"
                >
                  {{ unit.label }}
                </button>
              </div>
            </UiField>

            <UiField label="Шаг бронирования" required :error="errors.bookingStep">
              <UiSelect v-model="form.bookingStep" :options="bookingStepOptions" :placeholder="bookingStepOptions.length ? 'Выберите шаг' : 'Сначала задайте диапазон'" />
            </UiField>
          </div>

          <UiField class="listing-create__full" label="Адрес объекта" required :error="errors.bookingAddress">
            <UiAddressPicker
              v-model="form.bookingAddress"
              placeholder="Введите адрес бронирования"
              :suggestions="bookingAddressState.suggestions"
              :map-button-label="form.bookingAddressConfirmed ? 'Изменить на карте' : 'Выбрать на карте'"
              @select-suggestion="selectBookingAddressSuggestion"
              @open-map="openMapModal('booking')"
            />
          </UiField>

          <div class="listing-create__checkboxes">
            <UiCheckbox :model-value="form.licenseRequired" @update:model-value="form.licenseRequired = $event">
              Нужны права / лицензия
            </UiCheckbox>
            <UiCheckbox v-if="selectedKind === 'yacht'" :model-value="form.allYearSeason" @update:model-value="toggleAllYearSeason">
              Круглогодичная аренда (без сезонных ограничений)
            </UiCheckbox>
          </div>

          <div v-if="selectedKind === 'yacht'" class="listing-create__grid">
            <UiField label="Начало сезона" :error="errors.seasonStart">
              <UiDatePicker
                v-if="!form.allYearSeason"
                v-model="form.seasonStart"
                :max-date="seasonStartMaxDate"
                placeholder="Выберите дату"
              />
              <UiInput v-else :model-value="'Круглый год'" disabled />
            </UiField>
            <UiField label="Окончание сезона" :error="errors.seasonEnd">
              <UiDatePicker
                v-if="!form.allYearSeason"
                v-model="form.seasonEnd"
                :min-date="seasonEndMinDate"
                placeholder="Выберите дату"
              />
              <UiInput v-else :model-value="'Круглый год'" disabled />
            </UiField>
          </div>
          </article>

          <article v-else-if="currentStep === 3" key="step-params" class="listing-create__card">
          <h3>{{ selectedKind === 'yacht' ? 'Параметры яхты' : 'Параметры квартиры' }}</h3>

          <div v-if="selectedKind === 'yacht'" class="listing-create__grid">
            <UiField label="Марина / база" required :error="errors.yachtMarina">
              <UiInput v-model="form.yacht.marina" placeholder="Сочи, Имеретинский порт" />
            </UiField>
            <UiField label="Название яхты">
              <UiInput v-model="form.yacht.yachtName" placeholder="Sea Breeze" />
            </UiField>
            <UiField label="Регистрационный номер">
              <UiInput v-model="form.yacht.registrationNumber" placeholder="RU-000-123" />
            </UiField>
            <UiField label="Длина (ft)" :error="errors.yachtLengthFt">
              <UiDigitsInput v-model="form.yacht.lengthFt" :max-length="4" placeholder="41" />
            </UiField>
            <UiField label="Вместимость">
              <UiDigitsInput v-model="form.yacht.capacity" :max-length="2" placeholder="10" />
            </UiField>
            <UiField label="Кают">
              <UiDigitsInput v-model="form.yacht.cabins" :max-length="2" placeholder="3" />
            </UiField>
            <UiField label="Требуется капитан">
              <UiCheckbox :model-value="form.yacht.requiresCaptain" @update:model-value="form.yacht.requiresCaptain = $event">
                Да
              </UiCheckbox>
            </UiField>
            <UiField label="Экипаж включён">
              <UiCheckbox :model-value="form.yacht.crewIncluded" @update:model-value="form.yacht.crewIncluded = $event">
                Да
              </UiCheckbox>
            </UiField>
          </div>

          <div v-if="selectedKind === 'apartment'" class="listing-create__grid">
            <UiField label="Этаж">
              <UiDigitsInput v-model="form.apartment.floor" :max-length="2" placeholder="7" />
            </UiField>
            <UiField label="Комнат" required :error="errors.apartmentRooms">
              <UiDigitsInput v-model="form.apartment.rooms" :max-length="2" placeholder="2" />
            </UiField>
            <UiField label="Площадь (м²)">
              <UiDigitsInput v-model="form.apartment.areaSqm" :max-length="4" placeholder="56" />
            </UiField>
          </div>
          </article>

          <article v-else key="step-price" class="listing-create__card">
          <h3>Стоимость и отправка</h3>
          <div class="listing-create__grid">
            <UiField label="Стоимость за сутки (₽)" required :error="errors.pricePerDay">
              <UiMoneyInput v-model="form.pricePerDay" placeholder="12 000" />
            </UiField>
            <UiField label="Страховой депозит (₽)">
              <UiMoneyInput v-model="form.securityDeposit" placeholder="20 000" />
            </UiField>
            <UiField class="listing-create__full" label="Правила использования">
              <textarea
                v-model.trim="form.usageRules"
                class="listing-create__textarea"
                placeholder="Опишите основные правила для арендатора"
              />
            </UiField>
          </div>
          <p class="listing-create__field-note">Проверка на модерации занимает до 24 часов, обычно не более 10 минут.</p>
          </article>
        </Transition>

        <footer class="listing-create__actions">
          <button type="button" class="listing-create__ghost-btn" :disabled="currentStep === 0" @click="prevStep">
            Назад
          </button>

          <button v-if="!isLastStep" type="button" class="listing-create__primary-btn" @click="nextStep">
            Далее
          </button>

          <div v-else-if="!isEditMode" class="listing-create__submit-group">
            <button type="button" class="listing-create__white-btn" @click="submitDraft">
              Сохранить в черновик
            </button>
            <button type="button" class="listing-create__primary-btn" @click="submitModeration">
              Отправить на модерацию
            </button>
          </div>

          <button
            v-else-if="hasEditChanges"
            type="button"
            class="listing-create__primary-btn"
            @click="saveChanges"
          >
            Сохранить изменения
          </button>
        </footer>
      </section>
    </Transition>

    <Transition name="modal-fade">
      <div v-if="branchModal.open" class="listing-create__modal-overlay">
        <div class="listing-create__modal">
          <h3>Создать филиал</h3>
          <div class="listing-create__grid">
            <UiField label="Название" required :error="branchModal.errors.name">
              <UiInput v-model="branchModal.form.name" placeholder="Центральный филиал" />
            </UiField>
            <UiField label="Город" required :error="branchModal.errors.city">
              <UiInput v-model="branchModal.form.city" placeholder="Москва" />
            </UiField>
            <UiField label="Часовой пояс" :error="branchModal.errors.timezone">
              <UiSelect
                v-model="branchModal.form.timezone"
                :options="timezoneOptions"
                placeholder="Выберите часовой пояс"
              />
            </UiField>
            <UiField class="listing-create__full" label="Локация на карте" :error="branchModal.errors.location">
              <button type="button" class="listing-create__map-btn" @click="openMapModal('branch')">
                {{ mapButtonLabel }}
              </button>
              <div class="listing-create__address-preview" :class="{ 'listing-create__address-preview--empty': !branchModal.form.address }">
                {{ branchModal.form.address || 'Адрес пока не выбран' }}
              </div>
            </UiField>
            <UiField class="listing-create__full" label="График работы" :error="branchModal.errors.workSchedule">
              <div class="listing-create__schedule">
                <div
                  v-for="day in weekDays"
                  :key="day.key"
                  class="listing-create__schedule-row"
                >
                  <button
                    type="button"
                    class="listing-create__day-pill"
                    :class="{ 'listing-create__day-pill--off': !branchModal.form.workSchedule[day.key].isWorkday }"
                    @click="toggleWorkday(day.key)"
                  >
                    <strong>{{ day.label }}</strong>
                    <em>{{ branchModal.form.workSchedule[day.key].isWorkday ? 'Рабочий день' : 'Выходной' }}</em>
                  </button>
                  <div class="listing-create__time-pills">
                    <label class="listing-create__time-pill">
                      <span>Открытие</span>
                      <input
                        v-model="branchModal.form.workSchedule[day.key].open"
                        type="time"
                        :disabled="!branchModal.form.workSchedule[day.key].isWorkday"
                      >
                    </label>
                    <label class="listing-create__time-pill">
                      <span>Закрытие</span>
                      <input
                        v-model="branchModal.form.workSchedule[day.key].close"
                        type="time"
                        :disabled="!branchModal.form.workSchedule[day.key].isWorkday"
                      >
                    </label>
                  </div>
                </div>
              </div>
            </UiField>
            <UiField>
              <UiCheckbox :model-value="branchModal.form.isActive" @update:model-value="branchModal.form.isActive = $event">
                Филиал активен
              </UiCheckbox>
            </UiField>
          </div>
          <div class="listing-create__modal-actions">
            <button type="button" class="listing-create__ghost-btn" @click="closeBranchModal">Отмена</button>
            <button type="button" class="listing-create__primary-btn" @click="saveBranch">Сохранить</button>
          </div>
        </div>
      </div>
    </Transition>

    <Transition name="modal-fade">
      <div v-show="mapModal.open" class="listing-create__modal-overlay listing-create__modal-overlay--map">
        <div class="listing-create__map-modal">
          <div class="listing-create__map-head">
            <h3>{{ mapModalTitle }}</h3>
            <button type="button" class="listing-create__map-close" aria-label="Закрыть карту" @click="closeMapModal">
              ×
            </button>
          </div>

          <p class="listing-create__field-note">
            Введите адрес, вставьте координаты (например 55.751244, 37.618423) или поставьте точку на карте вручную.
          </p>

          <div class="listing-create__map-search">
            <form class="listing-create__map-search-form" @submit.prevent="submitMapSearch">
              <UiInput v-model="mapModal.query" placeholder="Адрес или координаты: 55.751244, 37.618423" />
            </form>
            <div v-if="mapModal.suggestions.length" class="listing-create__map-suggestions">
              <button
                v-for="item in mapModal.suggestions"
                :key="`${item.lat}_${item.lon}`"
                type="button"
                @click="selectMapSuggestion(item)"
              >
                {{ item.display_name }}
              </button>
            </div>
          </div>

          <div ref="branchMapRef" class="listing-create__map-canvas" />
          <p v-if="mapModal.loading || mapModal.searching" class="listing-create__field-note">
            {{ mapModal.loading ? 'Определяем адрес по точке...' : 'Ищем варианты адреса...' }}
          </p>

          <div class="listing-create__map-meta">
            <p>
              <strong>Адрес:</strong>
              <span>{{ mapModal.selectedAddress || 'Не выбран' }}</span>
            </p>
            <p v-if="mapModal.selectedLat && mapModal.selectedLon">
              <strong>Координаты:</strong>
              <span>{{ mapModal.selectedLat }}, {{ mapModal.selectedLon }}</span>
            </p>
          </div>

          <div class="listing-create__modal-actions">
            <button type="button" class="listing-create__ghost-btn" @click="closeMapModal">Отмена</button>
            <button type="button" class="listing-create__primary-btn" :disabled="!mapModal.selectedLat || !mapModal.selectedLon" @click="applyMapSelection">
              Применить точку
            </button>
          </div>
        </div>
      </div>
    </Transition>

    <Transition name="modal-fade">
      <div v-if="categoryModal.open" class="listing-create__modal-overlay">
        <div class="listing-create__modal listing-create__modal--compact">
          <h3>Создать категорию</h3>
          <div class="listing-create__grid listing-create__grid--single">
            <UiField label="Название" required :error="categoryModal.errors.name">
              <UiInput v-model="categoryModal.form.name" placeholder="Бизнес-класс" />
            </UiField>
            <UiField class="listing-create__full" label="Описание">
              <textarea v-model.trim="categoryModal.form.description" class="listing-create__textarea" />
            </UiField>
            <UiField>
              <UiCheckbox :model-value="categoryModal.form.isActive" @update:model-value="categoryModal.form.isActive = $event">
                Категория активна
              </UiCheckbox>
            </UiField>
          </div>
          <div class="listing-create__modal-actions">
            <button type="button" class="listing-create__ghost-btn" @click="closeCategoryModal">Отмена</button>
            <button type="button" class="listing-create__primary-btn" @click="saveCategory">Сохранить</button>
          </div>
        </div>
      </div>
    </Transition>

    <Transition name="modal-fade">
      <div v-if="resultModal.open" class="listing-create__modal-overlay">
        <div class="listing-create__result-modal">
          <span class="listing-create__result-icon">
            <svg v-if="resultModal.type === 'moderation'" viewBox="0 0 24 24" fill="none">
              <path d="M12 3 4 6v6c0 5 3.4 8 8 9 4.6-1 8-4 8-9V6l-8-3Z" />
              <path d="m9 12 2 2 4-4" />
            </svg>
            <svg v-else viewBox="0 0 24 24" fill="none">
              <path d="M7 3h7l5 5v13H7z" />
              <path d="M14 3v5h5" />
              <path d="M9 13h6M9 16h6" />
            </svg>
          </span>
          <h3>{{ resultModal.title }}</h3>
          <p>{{ resultModal.description }}</p>
          <div class="listing-create__modal-actions listing-create__modal-actions--right">
            <button type="button" class="listing-create__primary-btn" @click="closeResultModal">Понятно</button>
          </div>
        </div>
      </div>
    </Transition>
  </section>
</template>

<script setup lang="ts">
import 'leaflet/dist/leaflet.css'

import {
  createOwnerBranch,
  createOwnerCategory,
  createOwnerListing,
  getOwnerBranches,
  getOwnerListingBySlug,
  getOwnerCategories,
  reverseOwnerGeo,
  searchOwnerGeo,
  subscribeUploadProgress,
  updateOwnerListingBySlug,
  uploadListingImage,
} from '~/services/listingsService'
import type {
  BranchPayload,
  CategoryPayload,
  DurationUnit,
  GeoSuggestion,
  ListingCreatePayload,
  ListingDetail,
  ListingKind,
  ListingStatus,
  SelectOption,
} from '~/types/listings'
import {
  formatMapCoordinates,
  createMapTileLayer,
  MOSCOW_MAP_CENTER,
  MOSCOW_MAP_ZOOM,
  parseMapCoordinates,
} from '~/utils/mapCoordinates'

type ViewMode = 'choose' | 'form'

interface UploadItem {
  id: string
  name: string
  percent: number
  state: 'uploading' | 'done' | 'error'
  url: string
}

interface ListingForm {
  title: string
  branchId: string
  categoryId: string
  description: string
  bookingAddress: string
  bookingAddressConfirmed: boolean
  usePreviewForDetails: boolean
  minDurationValue: string
  minDurationUnit: DurationUnit
  maxDurationValue: string
  maxDurationUnit: DurationUnit
  bookingStep: string
  licenseRequired: boolean
  allYearSeason: boolean
  seasonStart: string
  seasonEnd: string
  yacht: {
    marina: string
    yachtName: string
    registrationNumber: string
    lengthFt: string
    capacity: string
    cabins: string
    requiresCaptain: boolean
    crewIncluded: boolean
  }
  apartment: {
    floor: string
    rooms: string
    areaSqm: string
  }
  pricePerDay: string
  securityDeposit: string
  usageRules: string
}

interface BranchRecord {
  id: number
  name: string
  city: string
}

interface CategoryRecord {
  id: number
  name: string
  code: string
}

type WorkDayKey = 'mon' | 'tue' | 'wed' | 'thu' | 'fri' | 'sat' | 'sun'

interface BranchWorkday {
  isWorkday: boolean
  open: string
  close: string
}

interface GeoSuggestion {
  display_name: string
  lat: string
  lon: string
}

type MapTarget = 'branch' | 'booking'

interface AddressFieldState {
  suggestions: GeoSuggestion[]
  searching: boolean
  suppressSearch: boolean
  lat: string
  lon: string
}

definePageMeta({
  layout: 'owner',
  middleware: ['owner-auth'],
  pageTransition: { name: 'owner-page', mode: 'out-in' },
})

const router = useRouter()
const route = useRoute()
const { push: notify } = useNotifications()

const viewMode = ref<ViewMode>('choose')
const selectedKind = ref<ListingKind | null>(null)
const currentStep = ref(0)
const completedSteps = ref<number[]>([])
const initialEditSnapshot = ref('')
const editStatusAction = ref<'draft' | 'moderation'>('draft')

const editSlug = computed(() => {
  const mode = String(route.query.mode || '').trim()
  const rawSlug = route.query.slug
  const slugValue = Array.isArray(rawSlug) ? rawSlug[0] : rawSlug
  if (mode !== 'edit') return ''
  return String(slugValue || '').trim()
})
const isEditMode = computed(() => !!editSlug.value)

const branches = ref<BranchRecord[]>([])
const categories = ref<CategoryRecord[]>([])

const previewUploads = ref<UploadItem[]>([])
const detailUploads = ref<UploadItem[]>([])

const previewInputRef = ref<HTMLInputElement | null>(null)
const detailInputRef = ref<HTMLInputElement | null>(null)
const errors = reactive<Record<string, string>>({})

const kindLabels: Record<ListingKind, string> = {
  yacht: 'Яхта',
  apartment: 'Квартира',
}

const durationUnits: Array<{ value: DurationUnit; label: string }> = [
  { value: 'minutes', label: 'Минуты' },
  { value: 'hours', label: 'Часы' },
  { value: 'days', label: 'Сутки' },
]
const weekDays: Array<{ key: WorkDayKey; label: string }> = [
  { key: 'mon', label: 'Понедельник' },
  { key: 'tue', label: 'Вторник' },
  { key: 'wed', label: 'Среда' },
  { key: 'thu', label: 'Четверг' },
  { key: 'fri', label: 'Пятница' },
  { key: 'sat', label: 'Суббота' },
  { key: 'sun', label: 'Воскресенье' },
]
const timezoneOptions: SelectOption[] = [
  { value: 'Europe/Kaliningrad', label: 'Калининград (МСК -1)' },
  { value: 'Europe/Moscow', label: 'Москва (МСК +0)' },
  { value: 'Europe/Samara', label: 'Самара (МСК +1)' },
  { value: 'Asia/Yekaterinburg', label: 'Екатеринбург (МСК +2)' },
  { value: 'Asia/Omsk', label: 'Омск (МСК +3)' },
  { value: 'Asia/Krasnoyarsk', label: 'Красноярск (МСК +4)' },
  { value: 'Asia/Irkutsk', label: 'Иркутск (МСК +5)' },
  { value: 'Asia/Yakutsk', label: 'Якутск (МСК +6)' },
  { value: 'Asia/Vladivostok', label: 'Владивосток (МСК +7)' },
  { value: 'Asia/Magadan', label: 'Магадан (МСК +8)' },
  { value: 'Asia/Kamchatka', label: 'Камчатка (МСК +9)' },
]
const DEFAULT_MAP_POINT = MOSCOW_MAP_CENTER

function createDefaultWorkSchedule() {
  return weekDays.reduce((acc, day) => {
    acc[day.key] = {
      isWorkday: true,
      open: '08:00',
      close: '18:00',
    }
    return acc
  }, {} as Record<WorkDayKey, BranchWorkday>)
}

function scheduleToPayload() {
  return weekDays.reduce<Record<string, unknown>>((acc, day) => {
    const schedule = branchModal.form.workSchedule[day.key]
    acc[day.key] = {
      is_workday: schedule.isWorkday,
      open: schedule.open,
      close: schedule.close,
    }
    return acc
  }, {})
}

const form = reactive<ListingForm>(createInitialForm())

const branchModal = reactive({
  open: false,
  form: {
    name: '',
    city: '',
    address: '',
    timezone: 'Europe/Moscow',
    latitude: '',
    longitude: '',
    workSchedule: createDefaultWorkSchedule(),
    isActive: true,
  },
  errors: {} as Record<string, string>,
})
const mapModal = reactive({
  open: false,
  target: 'branch' as MapTarget,
  query: '',
  suggestions: [] as GeoSuggestion[],
  selectedAddress: '',
  selectedLat: '',
  selectedLon: '',
  loading: false,
  searching: false,
  suppressSearch: false,
})
const bookingAddressState = reactive<AddressFieldState>({
  suggestions: [],
  searching: false,
  suppressSearch: false,
  lat: '',
  lon: '',
})
const branchMapRef = ref<HTMLElement | null>(null)
let mapSearchTimer: ReturnType<typeof setTimeout> | null = null
let bookingSearchTimer: ReturnType<typeof setTimeout> | null = null
let leafletMap: import('leaflet').Map | null = null
let leafletMarker: import('leaflet').Marker | null = null
let leafletLib: typeof import('leaflet') | null = null

const categoryModal = reactive({
  open: false,
  form: {
    name: '',
    description: '',
    isActive: true,
  },
  errors: {} as Record<string, string>,
})

const resultModal = reactive({
  open: false,
  type: 'draft' as ListingStatus,
  title: '',
  description: '',
})

const branchOptions = computed<SelectOption[]>(() => branches.value.map((item) => ({
  value: String(item.id),
  label: `${item.name} (${item.city})`,
})))
const mapButtonLabel = computed(() => (branchModal.form.address.trim() ? 'Изменить адрес' : 'Выбрать на карте'))
const mapModalTitle = computed(() => {
  if (mapModal.target === 'booking') return 'Выберите адрес объекта на карте'
  return 'Выберите точку филиала на карте'
})
const titlePlaceholder = computed(() => (
  selectedKind.value === 'apartment'
    ? 'Например, Квартира 2-комнатная у метро Парк Культуры'
    : 'Например, Яхта Bavaria 41 в Сочи'
))
const descriptionPlaceholder = computed(() => (
  selectedKind.value === 'apartment'
    ? 'Опишите квартиру: район, ремонт, условия проживания, удобства'
    : 'Опишите яхту, комплектацию, сезон и ключевые преимущества'
))
const categoryOptions = computed<SelectOption[]>(() => {
  const kind = selectedKind.value
  const source = kind
    ? categories.value.filter((item) => item.code.startsWith(`${kind}_`))
    : categories.value

  return source.map((item) => ({
    value: String(item.id),
    label: item.name,
  }))
})

const stepTitles = computed(() => [
  'Основное',
  'Фотографии',
  'Бронирование',
  selectedKind.value === 'yacht' ? 'Параметры яхты' : 'Параметры квартиры',
  'Стоимость',
])

const isLastStep = computed(() => currentStep.value === stepTitles.value.length - 1)
const seasonStartMaxDate = computed(() => (form.seasonEnd || undefined))
const seasonEndMinDate = computed(() => (form.seasonStart || undefined))
const hasEditChanges = computed(() => {
  if (!isEditMode.value || !selectedKind.value || !initialEditSnapshot.value) return false
  return createPayloadSnapshot(editStatusAction.value) !== initialEditSnapshot.value
})

const bookingStepOptions = computed<SelectOption[]>(() => {
  const minMinutes = toMinutes(form.minDurationValue, form.minDurationUnit)
  const maxMinutes = toMinutes(form.maxDurationValue, form.maxDurationUnit)
  if (!minMinutes || !maxMinutes || maxMinutes <= minMinutes) return []

  const options = new Map<number, string>()
  const add = (minutes: number, label: string) => {
    if (minutes <= maxMinutes) options.set(minutes, label)
  }

  add(30, '30 минут')
  add(60, '1 час')
  add(120, '2 часа')
  add(180, '3 часа')
  add(360, '6 часов')
  add(720, '12 часов')
  add(1440, '24 часа')

  const maxDays = maxMinutes / 1440
  if (maxDays >= 14) {
    add(1440, '1 день')
    add(10080, '7 дней')
  }
  if (maxDays > 30) add(30240, '21 день')

  return [...options.entries()]
    .sort((a, b) => a[0] - b[0])
    .map(([value, label]) => ({ value: String(value), label }))
})

watch([() => form.minDurationValue, () => form.minDurationUnit, () => form.maxDurationValue, () => form.maxDurationUnit], () => {
  if (form.bookingStep && !bookingStepOptions.value.some((item) => item.value === form.bookingStep)) {
    form.bookingStep = ''
  }
})

watch(() => form.allYearSeason, (enabled) => {
  if (!enabled) return
  form.seasonStart = ''
  form.seasonEnd = ''
  delete errors.seasonStart
  delete errors.seasonEnd
})

watch(() => form.usePreviewForDetails, (enabled) => {
  if (!enabled) return
  detailUploads.value = []
  delete errors.detailPhotos
})

watch(() => selectedKind.value, (kind) => {
  if (kind === 'apartment') {
    form.allYearSeason = true
    form.seasonStart = ''
    form.seasonEnd = ''
    delete errors.seasonStart
    delete errors.seasonEnd
  }

  if (form.categoryId && !categoryOptions.value.some((item) => item.value === form.categoryId)) {
    form.categoryId = ''
  }
})

watch(() => mapModal.query, (value) => {
  if (!mapModal.open || mapModal.suppressSearch) return
  if (mapSearchTimer) clearTimeout(mapSearchTimer)
  const query = value.trim()
  if (!query) {
    mapModal.suggestions = []
    return
  }

  const coordinates = parseMapCoordinates(query)
  if (coordinates) {
    mapSearchTimer = setTimeout(() => {
      void fetchGeoSuggestions(query)
    }, 120)
    return
  }

  if (query.length < 3) {
    mapModal.suggestions = []
    return
  }
  mapSearchTimer = setTimeout(() => {
    void fetchGeoSuggestions(query)
  }, 350)
})

watch(() => form.bookingAddress, (value) => {
  if (bookingAddressState.suppressSearch) return
  form.bookingAddressConfirmed = false
  if (bookingSearchTimer) clearTimeout(bookingSearchTimer)
  const query = value.trim()
  if (query.length < 3) {
    bookingAddressState.suggestions = []
    return
  }
  bookingSearchTimer = setTimeout(() => {
    void fetchAddressSuggestions(query, bookingAddressState)
  }, 320)
})

onBeforeUnmount(() => {
  if (mapSearchTimer) clearTimeout(mapSearchTimer)
  if (bookingSearchTimer) clearTimeout(bookingSearchTimer)
  if (leafletMap) {
    leafletMap.remove()
    leafletMap = null
    leafletMarker = null
  }
})

function createInitialForm(): ListingForm {
  return {
    title: '',
    branchId: '',
    categoryId: '',
    description: '',
    bookingAddress: '',
    bookingAddressConfirmed: false,
    usePreviewForDetails: true,
    minDurationValue: '1',
    minDurationUnit: 'days',
    maxDurationValue: '2',
    maxDurationUnit: 'days',
    bookingStep: '60',
    licenseRequired: false,
    allYearSeason: false,
    seasonStart: '',
    seasonEnd: '',
    yacht: {
      marina: '',
      yachtName: '',
      registrationNumber: '',
      lengthFt: '',
      capacity: '',
      cabins: '',
      requiresCaptain: false,
      crewIncluded: false,
    },
    apartment: {
      floor: '',
      rooms: '1',
      areaSqm: '',
    },
    pricePerDay: '',
    securityDeposit: '',
    usageRules: '',
  }
}

function resetAddressFieldState(state: AddressFieldState) {
  state.suggestions = []
  state.searching = false
  state.suppressSearch = false
  state.lat = ''
  state.lon = ''
}

function resetForm() {
  Object.assign(form, createInitialForm())
  previewUploads.value = []
  detailUploads.value = []
  resetAddressFieldState(bookingAddressState)
  initialEditSnapshot.value = ''
  editStatusAction.value = 'draft'
}

function clearErrors() {
  Object.keys(errors).forEach((key) => { delete errors[key] })
}

function createCategoryCode(name: string, kind: ListingKind) {
  const normalized = name
    .trim()
    .toLowerCase()
    .replace(/\s+/g, '_')
    .replace(/[^a-zа-яё0-9_]/gi, '')

  const suffix = Math.random().toString(36).slice(2, 6)
  const prefix = `${kind}_`
  const maxBaseLength = Math.max(1, 32 - prefix.length - suffix.length - 1)
  const base = (normalized || 'category').slice(0, maxBaseLength)
  return `${prefix}${base}_${suffix}`
}

async function loadMetadata() {
  try {
    const [branchItems, categoryItems] = await Promise.all([getOwnerBranches(), getOwnerCategories()])
    branches.value = branchItems.map((item) => ({ id: item.id, name: item.name, city: item.city }))
    categories.value = categoryItems.map((item) => ({ id: item.id, name: item.name, code: item.code }))
  } catch (error) {
    notify(error instanceof Error ? error.message : 'Не удалось загрузить филиалы и категории', 'error')
  }
}

function startCreate(kind: ListingKind) {
  if (isEditMode.value) return
  selectedKind.value = kind
  currentStep.value = 0
  completedSteps.value = []
  resetForm()
  if (kind === 'apartment') form.allYearSeason = true
  clearErrors()
  viewMode.value = 'form'
}

function goBackToChoose() {
  if (isEditMode.value) return
  selectedKind.value = null
  currentStep.value = 0
  completedSteps.value = []
  resetForm()
  clearErrors()
  viewMode.value = 'choose'
}

function isStepCompleted(step: number) {
  return completedSteps.value.includes(step)
}

function isStepAccessible(step: number) {
  if (isEditMode.value) return true
  return step <= currentStep.value || isStepCompleted(step)
}

function markStepCompleted(step: number) {
  if (isStepCompleted(step)) return
  completedSteps.value = [...completedSteps.value, step].sort((a, b) => a - b)
}

function nextStep() {
  if (!validateStep(currentStep.value)) return
  markStepCompleted(currentStep.value)
  currentStep.value += 1
}

function prevStep() {
  clearErrors()
  if (currentStep.value > 0) {
    markStepCompleted(currentStep.value)
    currentStep.value -= 1
  }
}

function goToStep(step: number) {
  if (!isStepAccessible(step)) return
  if (step < currentStep.value) markStepCompleted(currentStep.value)
  clearErrors()
  currentStep.value = step
}

function toMinutes(value: string, unit: DurationUnit): number {
  const amount = Number(value)
  if (!Number.isFinite(amount) || amount <= 0) return 0
  if (unit === 'minutes') return amount
  if (unit === 'hours') return amount * 60
  return amount * 1440
}

function previewUrls() {
  return previewUploads.value.filter((item) => item.state === 'done' && item.url).map((item) => item.url)
}

function detailUrls() {
  return detailUploads.value.filter((item) => item.state === 'done' && item.url).map((item) => item.url)
}

function hasUploadInProgress() {
  return [...previewUploads.value, ...detailUploads.value].some((item) => item.state === 'uploading')
}

function hasUploadErrors() {
  return [...previewUploads.value, ...detailUploads.value].some((item) => item.state === 'error')
}

function validateStep(step: number): boolean {
  clearErrors()

  if (step === 0) {
    if (!form.title.trim()) errors.title = 'Введите название объекта'
    if (!form.branchId) errors.branchId = 'Выберите филиал'
    if (!form.categoryId) errors.categoryId = 'Выберите категорию'
  }

  if (step === 1) {
    if (hasUploadInProgress()) errors.previewPhotos = 'Дождитесь завершения загрузки файлов'
    if (hasUploadErrors()) errors.previewPhotos = 'Есть ошибки загрузки. Удалите проблемные файлы и загрузите заново'
    if (!previewUrls().length) errors.previewPhotos = 'Добавьте минимум одно фото превью'
    if (!form.usePreviewForDetails && !detailUrls().length) {
      errors.detailPhotos = 'Добавьте минимум одно фото для детальной карточки'
    }
  }

  if (step === 2) {
    const minMinutes = toMinutes(form.minDurationValue, form.minDurationUnit)
    const maxMinutes = toMinutes(form.maxDurationValue, form.maxDurationUnit)

    if (!minMinutes) errors.minDuration = 'Введите минимальный срок'
    if (!maxMinutes) errors.maxDuration = 'Введите максимальный срок'
    if (minMinutes && minMinutes < 1440) errors.minDuration = 'Минимальный срок не может быть меньше 24 часов'
    if (minMinutes && maxMinutes && maxMinutes <= minMinutes) errors.maxDuration = 'Максимум должен быть больше минимума'
    if (minMinutes && maxMinutes && (maxMinutes - minMinutes) < 1440) errors.maxDuration = 'Диапазон должен быть не меньше 24 часов'
    if (!form.bookingStep) errors.bookingStep = 'Выберите шаг бронирования'
    if (!form.bookingAddress.trim()) {
      errors.bookingAddress = 'Укажите адрес объекта'
    } else if (!form.bookingAddressConfirmed) {
      errors.bookingAddress = 'Выберите адрес из подсказок или через карту'
    }

    if (selectedKind.value === 'yacht' && !form.allYearSeason) {
      if (!form.seasonStart) errors.seasonStart = 'Укажите дату начала сезона'
      if (!form.seasonEnd) errors.seasonEnd = 'Укажите дату окончания сезона'
      if (form.seasonStart && form.seasonEnd && form.seasonStart > form.seasonEnd) {
        errors.seasonEnd = 'Окончание не может быть раньше начала'
      }
    }
  }

  if (step === 3 && selectedKind.value === 'yacht') {
    if (!form.yacht.marina.trim()) errors.yachtMarina = 'Укажите марину или базу'
    if (!form.yacht.lengthFt) errors.yachtLengthFt = 'Укажите длину'
  }

  if (step === 3 && selectedKind.value === 'apartment') {
    if (!form.apartment.rooms) errors.apartmentRooms = 'Укажите количество комнат'
  }

  if (step === 4) {
    if (!form.pricePerDay) errors.pricePerDay = 'Введите стоимость за сутки'
  }

  return Object.keys(errors).length === 0
}

function validateAllSteps() {
  for (let step = 0; step < stepTitles.value.length; step += 1) {
    if (!validateStep(step)) {
      currentStep.value = step
      return false
    }
    markStepCompleted(step)
  }
  return true
}

function generateUploadId(): string {
  if (typeof crypto !== 'undefined' && typeof crypto.randomUUID === 'function') return crypto.randomUUID()
  return `${Date.now()}_${Math.random().toString(16).slice(2)}`
}

function openPreviewDialog() {
  previewInputRef.value?.click()
}

function openDetailDialog() {
  detailInputRef.value?.click()
}

function onPreviewFilesPicked(event: Event) {
  const input = event.target as HTMLInputElement
  const files = Array.from(input.files ?? [])
  queueUploads(files, 'preview')
  input.value = ''
}

function onDetailFilesPicked(event: Event) {
  if (form.usePreviewForDetails) return
  const input = event.target as HTMLInputElement
  const files = Array.from(input.files ?? [])
  queueUploads(files, 'detail')
  input.value = ''
}

function queueUploads(files: File[], bucket: 'preview' | 'detail') {
  const target = bucket === 'preview' ? previewUploads.value : detailUploads.value
  const maxCount = bucket === 'preview' ? 5 : 15
  const available = maxCount - target.length
  if (available <= 0) {
    notify(`Достигнут лимит: ${maxCount} файлов`, 'error')
    return
  }

  const nextFiles = files.slice(0, available)
  for (const file of nextFiles) {
    const item = reactive<UploadItem>({
      id: `${Date.now()}_${Math.random().toString(16).slice(2)}`,
      name: file.name,
      percent: 0,
      state: 'uploading',
      url: '',
    })
    target.push(item)
    void uploadSingleFile(file, item, bucket)
  }
}

async function uploadSingleFile(file: File, item: UploadItem, bucket: 'preview' | 'detail') {
  const uploadId = generateUploadId()
  let unsubscribe = () => {}
  let finalized = false

  try {
    unsubscribe = subscribeUploadProgress(uploadId, (event) => {
      if (finalized && event.state !== 'done') return
      const incomingPercent = typeof event.percent === 'number' ? event.percent : 0
      if (incomingPercent >= item.percent) {
        item.percent = incomingPercent
      }

      if (event.state === 'error') item.state = 'error'
      else if (event.state === 'done') item.state = 'done'
      else if (event.state === 'uploading') item.state = 'uploading'
    })

    const response = await uploadListingImage(file, uploadId, bucket)
    finalized = true
    item.url = response.url
    item.percent = 100
    item.state = 'done'
  } catch {
    finalized = true
    item.state = 'error'
    item.percent = 0
    notify(`Ошибка загрузки файла: ${file.name}`, 'error')
  } finally {
    unsubscribe()
  }
}

function removePreviewUpload(id: string) {
  previewUploads.value = previewUploads.value.filter((item) => item.id !== id)
}

function removeDetailUpload(id: string) {
  detailUploads.value = detailUploads.value.filter((item) => item.id !== id)
}

function toggleUsePreviewForDetails(enabled: boolean) {
  form.usePreviewForDetails = enabled
  if (enabled) detailUploads.value = []
}

function toggleAllYearSeason(enabled: boolean) {
  if (selectedKind.value !== 'yacht') {
    form.allYearSeason = true
    return
  }
  form.allYearSeason = enabled
}

function toggleWorkday(day: WorkDayKey) {
  branchModal.form.workSchedule[day].isWorkday = !branchModal.form.workSchedule[day].isWorkday
}

function openBranchModal() {
  branchModal.open = true
}

function closeBranchModal() {
  branchModal.open = false
  closeMapModal()
  branchModal.errors = {}
}

function setBookingAddressSilently(value: string) {
  bookingAddressState.suppressSearch = true
  form.bookingAddress = value
  setTimeout(() => {
    bookingAddressState.suppressSearch = false
  }, 0)
}

function setMapQuerySilently(value: string) {
  mapModal.suppressSearch = true
  mapModal.query = value
  setTimeout(() => {
    mapModal.suppressSearch = false
  }, 0)
}

async function preloadLeaflet() {
  if (!process.client || leafletLib) return
  leafletLib = await import('leaflet')
}

async function ensureLeafletMap() {
  if (!branchMapRef.value || !process.client) return
  await preloadLeaflet()
  if (!leafletLib) return

  if (!leafletMap) {
    leafletMap = leafletLib.map(branchMapRef.value, {
      zoomControl: true,
      attributionControl: false,
      preferCanvas: true,
    }).setView([DEFAULT_MAP_POINT.lat, DEFAULT_MAP_POINT.lon], MOSCOW_MAP_ZOOM)

    createMapTileLayer(leafletLib).addTo(leafletMap)

    leafletMap.on('click', (event: { latlng: { lat: number; lng: number } }) => {
      void setMapPoint(event.latlng.lat, event.latlng.lng, true)
    })
  }

  setTimeout(() => {
    leafletMap?.invalidateSize()
  }, 0)
}

function createMarkerIcon() {
  if (!leafletLib) return undefined
  return leafletLib.divIcon({
    className: 'listing-create__map-marker',
    html: '<span></span>',
    iconSize: [26, 26],
    iconAnchor: [13, 26],
  })
}

async function setMapPoint(lat: number, lon: number, resolveAddress: boolean) {
  if (!leafletMap || !leafletLib) return
  const coordinates: [number, number] = [lat, lon]

  if (!leafletMarker) {
    leafletMarker = leafletLib.marker(coordinates, {
      draggable: true,
      icon: createMarkerIcon(),
    }).addTo(leafletMap)
    leafletMarker.on('dragend', () => {
      const position = leafletMarker?.getLatLng()
      if (!position) return
      void setMapPoint(position.lat, position.lng, true)
    })
  } else {
    leafletMarker.setLatLng(coordinates)
  }

  leafletMap.setView(coordinates, 15)
  mapModal.selectedLat = lat.toFixed(6)
  mapModal.selectedLon = lon.toFixed(6)

  if (resolveAddress) {
    await resolveMapAddress()
  }
}

async function resolveMapAddress() {
  if (!mapModal.selectedLat || !mapModal.selectedLon) return
  try {
    mapModal.loading = true
    const point = await reverseOwnerGeo(mapModal.selectedLat, mapModal.selectedLon)
    mapModal.selectedAddress = point.display_name || mapModal.selectedAddress
    if (point.display_name) setMapQuerySilently(point.display_name)
  } catch {
    notify('Не удалось получить адрес по координатам', 'error')
  } finally {
    mapModal.loading = false
  }
}

async function fetchAddressSuggestions(query: string, state: AddressFieldState) {
  try {
    state.searching = true
    state.suggestions = await searchOwnerGeo(query)
  } catch {
    state.suggestions = []
  } finally {
    state.searching = false
  }
}

async function fetchGeoSuggestions(query: string) {
  const coordinates = parseMapCoordinates(query)
  if (coordinates) {
    mapModal.searching = false
    mapModal.suggestions = [{
      display_name: `Координаты: ${formatMapCoordinates(coordinates.lat, coordinates.lon)}`,
      lat: String(coordinates.lat),
      lon: String(coordinates.lon),
    }]
    return
  }

  try {
    mapModal.searching = true
    mapModal.suggestions = await searchOwnerGeo(query)
  } catch {
    mapModal.suggestions = []
  } finally {
    mapModal.searching = false
  }
}

async function submitMapSearch() {
  const query = mapModal.query.trim()
  const coordinates = parseMapCoordinates(query)
  if (coordinates) {
    mapModal.suggestions = []
    await setMapPoint(coordinates.lat, coordinates.lon, true)
    return
  }
  if (mapModal.suggestions.length === 1) {
    await selectMapSuggestion(mapModal.suggestions[0])
  }
}

function applyBookingAddressSelection(item: GeoSuggestion) {
  bookingAddressState.lat = item.lat
  bookingAddressState.lon = item.lon
  setBookingAddressSilently(item.display_name)
  form.bookingAddressConfirmed = true
  bookingAddressState.suggestions = []
}

function selectBookingAddressSuggestion(item: GeoSuggestion) {
  applyBookingAddressSelection(item)
}

async function openMapModal(target: MapTarget) {
  mapModal.target = target
  mapModal.open = true
  mapModal.suggestions = []

  if (target === 'branch') {
    mapModal.selectedAddress = branchModal.form.address.trim()
    mapModal.selectedLat = branchModal.form.latitude.trim()
    mapModal.selectedLon = branchModal.form.longitude.trim()
  } else {
    mapModal.selectedAddress = form.bookingAddress.trim()
    mapModal.selectedLat = bookingAddressState.lat
    mapModal.selectedLon = bookingAddressState.lon
  }
  setMapQuerySilently(mapModal.selectedAddress)

  await nextTick()
  await ensureLeafletMap()

  const lat = Number(mapModal.selectedLat)
  const lon = Number(mapModal.selectedLon)
  if (Number.isFinite(lat) && Number.isFinite(lon)) {
    await setMapPoint(lat, lon, !mapModal.selectedAddress)
    return
  }

  const addressQuery = mapModal.selectedAddress.trim()
  if (addressQuery.length >= 3) {
    try {
      const options = await searchOwnerGeo(addressQuery)
      const first = options[0]
      if (first) {
        mapModal.selectedAddress = first.display_name
        setMapQuerySilently(first.display_name)
        await setMapPoint(Number(first.lat), Number(first.lon), false)
        return
      }
    } catch {
      // fallback to default map point below
    }
  }

  mapModal.selectedAddress = DEFAULT_MAP_POINT.address
  setMapQuerySilently(DEFAULT_MAP_POINT.address)
  await setMapPoint(DEFAULT_MAP_POINT.lat, DEFAULT_MAP_POINT.lon, false)
}

function closeMapModal() {
  mapModal.open = false
  mapModal.suggestions = []
  if (mapSearchTimer) clearTimeout(mapSearchTimer)
}

async function selectMapSuggestion(item: GeoSuggestion) {
  mapModal.suggestions = []
  const lat = Number(item.lat)
  const lon = Number(item.lon)
  if (!Number.isFinite(lat) || !Number.isFinite(lon)) return

  const isCoordinatePick = item.display_name.startsWith('Координаты:')
  if (isCoordinatePick) {
    setMapQuerySilently(formatMapCoordinates(lat, lon))
    await setMapPoint(lat, lon, true)
    return
  }

  mapModal.selectedAddress = item.display_name
  setMapQuerySilently(item.display_name)
  await setMapPoint(lat, lon, false)
}

function applyMapSelection() {
  if (!mapModal.selectedLat || !mapModal.selectedLon) return
  if (mapModal.target === 'branch') {
    branchModal.form.latitude = mapModal.selectedLat
    branchModal.form.longitude = mapModal.selectedLon
    if (mapModal.selectedAddress) branchModal.form.address = mapModal.selectedAddress
    else branchModal.form.address = formatMapCoordinates(Number(mapModal.selectedLat), Number(mapModal.selectedLon))
    closeMapModal()
    return
  }

  applyBookingAddressSelection({
    display_name: mapModal.selectedAddress || formatMapCoordinates(Number(mapModal.selectedLat), Number(mapModal.selectedLon)),
    lat: mapModal.selectedLat,
    lon: mapModal.selectedLon,
  })
  closeMapModal()
}

function validateBranchModal() {
  branchModal.errors = {}
  if (!branchModal.form.name.trim()) branchModal.errors.name = 'Введите название филиала'
  if (!branchModal.form.city.trim()) branchModal.errors.city = 'Введите город'
  if (!branchModal.form.timezone.trim()) branchModal.errors.timezone = 'Введите часовой пояс'
  if (!branchModal.form.latitude.trim() || !branchModal.form.longitude.trim() || !branchModal.form.address.trim()) {
    branchModal.errors.location = 'Выберите точку на карте'
  }

  let hasWorkday = false
  for (const day of weekDays) {
    const schedule = branchModal.form.workSchedule[day.key]
    if (!schedule.isWorkday) continue
    hasWorkday = true
    if (!schedule.open || !schedule.close) {
      branchModal.errors.workSchedule = 'Укажите время открытия и закрытия для рабочих дней'
      break
    }
    if (schedule.open >= schedule.close) {
      branchModal.errors.workSchedule = 'Время закрытия должно быть позже времени открытия'
      break
    }
  }
  if (!hasWorkday) {
    branchModal.errors.workSchedule = 'Укажите хотя бы один рабочий день'
  }

  return Object.keys(branchModal.errors).length === 0
}

async function saveBranch() {
  if (!validateBranchModal()) return

  try {
    const payload: BranchPayload = {
      name: branchModal.form.name.trim(),
      city: branchModal.form.city.trim(),
      address: branchModal.form.address.trim(),
      timezone: branchModal.form.timezone.trim(),
      latitude: branchModal.form.latitude.trim(),
      longitude: branchModal.form.longitude.trim(),
      workSchedule: scheduleToPayload(),
      isActive: branchModal.form.isActive,
    }
    const created = await createOwnerBranch(payload)
    branches.value = [{ id: created.id, name: created.name, city: created.city }, ...branches.value]
    form.branchId = String(created.id)
    closeBranchModal()
  } catch (error) {
    notify(error instanceof Error ? error.message : 'Не удалось создать филиал', 'error')
  }
}

function openCategoryModal() {
  categoryModal.open = true
}

function closeCategoryModal() {
  categoryModal.open = false
  categoryModal.errors = {}
}

function validateCategoryModal() {
  categoryModal.errors = {}
  if (!categoryModal.form.name.trim()) categoryModal.errors.name = 'Введите название категории'
  return Object.keys(categoryModal.errors).length === 0
}

async function saveCategory() {
  if (!validateCategoryModal()) return

  try {
    const kind = selectedKind.value
    if (!kind) {
      notify('Сначала выберите тип объекта', 'error')
      return
    }

    const payload: CategoryPayload = {
      code: createCategoryCode(categoryModal.form.name, kind),
      name: categoryModal.form.name.trim(),
      description: categoryModal.form.description.trim(),
      isActive: categoryModal.form.isActive,
    }
    const created = await createOwnerCategory(payload)
    categories.value = [{ id: created.id, name: created.name, code: created.code }, ...categories.value]
    form.categoryId = String(created.id)
    closeCategoryModal()
  } catch (error) {
    notify(error instanceof Error ? error.message : 'Не удалось создать категорию', 'error')
  }
}

function normalizeDurationUnit(unit: unknown): DurationUnit {
  if (unit === 'minutes' || unit === 'hours' || unit === 'days') return unit
  return 'days'
}

function extractNameFromUrl(url: string, fallback: string) {
  const clean = url.split('?')[0].split('#')[0]
  const parts = clean.split('/')
  const last = parts[parts.length - 1] || ''
  return last || fallback
}

function createUploadItemFromUrl(url: string, index: number, bucket: 'preview' | 'detail'): UploadItem {
  return {
    id: `${bucket}_${index}_${Math.random().toString(16).slice(2)}`,
    name: extractNameFromUrl(url, `${bucket}_${index + 1}.jpg`),
    percent: 100,
    state: 'done',
    url,
  }
}

function applyEditListingData(detail: ListingDetail) {
  resetForm()
  clearErrors()

  selectedKind.value = detail.kind
  viewMode.value = 'form'
  currentStep.value = 0
  completedSteps.value = []

  form.title = detail.title || ''
  form.branchId = detail.branchId ? String(detail.branchId) : ''
  form.categoryId = detail.categoryId ? String(detail.categoryId) : ''
  form.description = detail.description || ''
  const initialBookingAddress = detail.details?.bookingAddress || detail.details?.apartment?.address || ''
  setBookingAddressSilently(initialBookingAddress)
  bookingAddressState.suggestions = []
  bookingAddressState.lat = ''
  bookingAddressState.lon = ''
  form.bookingAddressConfirmed = !!initialBookingAddress.trim()
  form.usePreviewForDetails = detail.details?.usePreviewForDetails !== false
  form.minDurationValue = String(detail.details?.minDuration?.value ?? 1)
  form.minDurationUnit = normalizeDurationUnit(detail.details?.minDuration?.unit)
  form.maxDurationValue = String(detail.details?.maxDuration?.value ?? 2)
  form.maxDurationUnit = normalizeDurationUnit(detail.details?.maxDuration?.unit)
  form.bookingStep = String(detail.details?.bookingStepMinutes ?? 60)
  form.licenseRequired = Boolean(detail.details?.licenseRequired)
  form.allYearSeason = detail.kind === 'apartment' ? true : detail.details?.allYearSeason !== false
  form.seasonStart = detail.kind === 'yacht' && !form.allYearSeason ? (detail.details?.seasonStart || '') : ''
  form.seasonEnd = detail.kind === 'yacht' && !form.allYearSeason ? (detail.details?.seasonEnd || '') : ''

  form.yacht.marina = detail.details?.yacht?.marina || ''
  form.yacht.yachtName = detail.details?.yacht?.yachtName || ''
  form.yacht.registrationNumber = detail.details?.yacht?.registrationNumber || ''
  form.yacht.lengthFt = detail.details?.yacht?.lengthFt || ''
  form.yacht.capacity = detail.details?.yacht?.capacity ? String(detail.details.yacht.capacity) : ''
  form.yacht.cabins = detail.details?.yacht?.cabins ? String(detail.details.yacht.cabins) : ''
  form.yacht.requiresCaptain = Boolean(detail.details?.yacht?.requiresCaptain)
  form.yacht.crewIncluded = Boolean(detail.details?.yacht?.crewIncluded)

  form.apartment.floor = detail.details?.apartment?.floor ? String(detail.details.apartment.floor) : ''
  form.apartment.rooms = detail.details?.apartment?.rooms ? String(detail.details.apartment.rooms) : '1'
  form.apartment.areaSqm = detail.details?.apartment?.areaSqm || ''

  form.pricePerDay = detail.details?.pricePerDay || ''
  form.securityDeposit = detail.details?.securityDeposit || ''
  form.usageRules = detail.details?.usageRules || ''

  const previewSource = detail.details?.previewPhotos?.length ? detail.details.previewPhotos : detail.photos
  previewUploads.value = previewSource.map((url, index) => createUploadItemFromUrl(url, index, 'preview'))

  if (form.usePreviewForDetails) {
    detailUploads.value = []
  } else {
    const detailSource = detail.details?.detailPhotos?.length ? detail.details.detailPhotos : detail.photos
    detailUploads.value = detailSource.map((url, index) => createUploadItemFromUrl(url, index, 'detail'))
  }

  editStatusAction.value = detail.details?.statusAction === 'moderation' ? 'moderation' : 'draft'
  initialEditSnapshot.value = createPayloadSnapshot(editStatusAction.value)
}

function createListingPayload(statusAction: 'draft' | 'moderation'): ListingCreatePayload | null {
  if (!selectedKind.value) return null
  const preview = previewUrls()
  const detail = form.usePreviewForDetails ? preview : detailUrls()

  return {
    kind: selectedKind.value,
    title: form.title.trim(),
    description: form.description.trim(),
    branchId: Number(form.branchId),
    categoryId: Number(form.categoryId),
    previewPhotos: preview,
    detailPhotos: detail,
    usePreviewForDetails: form.usePreviewForDetails,
    minDurationValue: Number(form.minDurationValue),
    minDurationUnit: form.minDurationUnit,
    maxDurationValue: Number(form.maxDurationValue),
    maxDurationUnit: form.maxDurationUnit,
    bookingStepMinutes: Number(form.bookingStep),
    licenseRequired: form.licenseRequired,
    bookingAddress: form.bookingAddress.trim(),
    allYearSeason: selectedKind.value === 'yacht' ? form.allYearSeason : true,
    seasonStart: selectedKind.value === 'yacht' && !form.allYearSeason ? form.seasonStart : undefined,
    seasonEnd: selectedKind.value === 'yacht' && !form.allYearSeason ? form.seasonEnd : undefined,
    yacht: selectedKind.value === 'yacht'
      ? {
          marina: form.yacht.marina.trim(),
          yachtName: form.yacht.yachtName.trim(),
          registrationNumber: form.yacht.registrationNumber.trim(),
          lengthFt: form.yacht.lengthFt,
          capacity: form.yacht.capacity,
          cabins: form.yacht.cabins,
          requiresCaptain: form.yacht.requiresCaptain,
          crewIncluded: form.yacht.crewIncluded,
        }
      : undefined,
    apartment: selectedKind.value === 'apartment'
      ? {
          address: form.bookingAddress.trim(),
          floor: form.apartment.floor,
          rooms: form.apartment.rooms,
          areaSqm: form.apartment.areaSqm,
        }
      : undefined,
    pricePerDay: form.pricePerDay,
    securityDeposit: form.securityDeposit,
    usageRules: form.usageRules.trim(),
    statusAction,
  }
}

function createPayloadSnapshot(statusAction: 'draft' | 'moderation') {
  const payload = createListingPayload(statusAction)
  if (!payload) return ''
  return JSON.stringify(payload)
}

async function loadEditListing() {
  if (!editSlug.value) {
    notify('Не передан slug для редактирования', 'error')
    await router.push('/owner/listings')
    return
  }

  try {
    const detail = await getOwnerListingBySlug(editSlug.value)
    applyEditListingData(detail)
  } catch (error) {
    notify(error instanceof Error ? error.message : 'Не удалось загрузить объявление для редактирования', 'error')
    await router.push('/owner/listings')
  }
}

function submitDraft() {
  void submitListing('draft')
}

function submitModeration() {
  void submitListing('moderation')
}

function saveChanges() {
  void submitListing(editStatusAction.value)
}

async function submitListing(statusAction: 'draft' | 'moderation') {
  if (!selectedKind.value) return
  const payload = createListingPayload(statusAction)
  if (!payload) return
  if (isEditMode.value && !hasEditChanges.value) return
  if (!validateAllSteps()) {
    notify('Проверьте обязательные поля формы', 'error')
    return
  }

  try {
    if (isEditMode.value && editSlug.value) {
      const updated = await updateOwnerListingBySlug(editSlug.value, payload)
      initialEditSnapshot.value = createPayloadSnapshot(editStatusAction.value)
      notify('Изменения сохранены', 'success')
      await router.push(`/owner/listings/${updated.slug || editSlug.value}`)
      return
    }

    await createOwnerListing(payload)

    resultModal.type = statusAction
    if (statusAction === 'moderation') {
      resultModal.title = 'Ваше объявление отправлено на модерацию'
      resultModal.description = 'Проверка займет до 24 часов, обычно не более 10 минут.'
    } else {
      resultModal.title = 'Объявление сохранено в черновик'
      resultModal.description = 'Вы сможете вернуться к редактированию и отправить его на модерацию позже.'
    }
    resultModal.open = true
  } catch (error) {
    notify(error instanceof Error ? error.message : 'Не удалось создать объявление', 'error')
  }
}

function closeResultModal() {
  resultModal.open = false
  router.push('/owner/listings')
}

onMounted(async () => {
  await loadMetadata()
  await preloadLeaflet()
  if (isEditMode.value) {
    viewMode.value = 'form'
    await loadEditListing()
  }
})
</script>

<style scoped lang="scss">
@use '~/assets/scss/tokens' as t;

.listing-create {
  display: flex;
  flex-direction: column;
  gap: 16px;

  &__header {
    display: flex;
    align-items: center;
    min-height: 30px;
  }

  &__back-link {
    width: fit-content;
    color: t.$color-primary;
    font-family: t.$font-heading;
    font-size: 14px;
    font-weight: 600;
  }

  &__choose {
    min-height: 72vh;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    gap: 10px;
    border-radius: 16px;
    border: 1px solid #ececec;
    background: #fff;
    padding: 30px 20px;

    h2 {
      margin: 0;
      font-family: t.$font-heading;
      font-size: 32px;
      color: #373737;
      font-weight: 700;
    }

    p {
      margin: 0;
      color: #6a6a6a;
      font-size: 15px;
    }
  }

  &__cards {
    margin-top: 14px;
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 20px;
    width: min(760px, 100%);
  }

  &__kind-card {
    min-height: 290px;
    border-radius: 20px;
    border: 1px solid #e7e7e7;
    background: #fff;
    padding: 24px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    text-align: center;
    transition: all 0.35s ease;

    &:hover {
      border-color: t.$color-primary;
      background: #f5fbf8;
      box-shadow: 0 14px 32px rgba(37, 89, 70, 0.12);
      transform: translateY(-4px);
    }

    strong {
      margin-top: 16px;
      font-family: t.$font-heading;
      font-size: 28px;
      color: #255946;
      font-weight: 700;
    }

    p {
      margin-top: 10px;
      font-size: 14px;
      line-height: 20px;
      color: #5d5c5c;
    }
  }

  &__kind-icon {
    width: 86px;
    height: 86px;
    border-radius: 16px;
    background: #edf6f1;
    display: grid;
    place-items: center;

    svg {
      width: 54px;
      height: 54px;
      stroke: t.$color-primary;
      stroke-width: 1.6;
      stroke-linecap: round;
      stroke-linejoin: round;
    }
  }

  &__form-view {
    border-radius: 16px;
    border: 1px solid #ececec;
    background: #fff;
    padding: 18px;
    display: flex;
    flex-direction: column;
    gap: 16px;
  }

  &__top-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 10px;
  }

  &__kind-badge {
    border-radius: 8px;
    padding: 6px 10px;
    background: #edf6f1;
    color: t.$color-primary;
    font-family: t.$font-heading;
    font-size: 13px;
    font-weight: 700;
  }

  &__mode-pill {
    border-radius: 8px;
    padding: 6px 10px;
    border: 1px solid #d7e7de;
    background: #fff;
    color: #4f6258;
    font-family: t.$font-heading;
    font-size: 12px;
    font-weight: 700;
  }

  &__steps {
    display: grid;
    grid-template-columns: repeat(5, minmax(0, 1fr));
    gap: 10px;
    padding: 0;
    border-radius: 0;
    background: transparent;
    border: none;
    box-shadow: none;
  }

  &__step {
    min-height: 72px;
    border-radius: 14px 24px 14px 24px;
    border: 1px solid #dbe7e1;
    background: linear-gradient(145deg, #ffffff 0%, #f4faf7 100%);
    display: flex;
    align-items: center;
    gap: 9px;
    padding: 12px 10px 12px 12px;
    transition: all 0.35s ease, box-shadow 0.35s ease;
    cursor: pointer;
    text-align: left;
    width: 100%;
    position: relative;
    overflow: clip;

    &:disabled {
      cursor: default;
    }

    &::before {
      content: '';
      position: absolute;
      inset: 0;
      background: radial-gradient(circle at 10% 15%, rgba(37, 89, 70, 0.08), transparent 58%);
      pointer-events: none;
      opacity: 0.8;
    }

    span {
      width: 24px;
      height: 24px;
      border-radius: 50%;
      background: #eef2f0;
      color: #6a6a6a;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      font-family: t.$font-heading;
      font-size: 12px;
      font-weight: 700;
      flex-shrink: 0;
      position: relative;
      z-index: 1;
      border: 1px solid #d9e2dd;
    }

    p {
      margin: 0;
      font-family: t.$font-heading;
      font-size: 13px;
      line-height: 16px;
      color: #6a6a6a;
      position: relative;
      z-index: 1;
    }

    &--active {
      border-color: rgba(37, 89, 70, 0.42);
      background: linear-gradient(145deg, #ffffff 0%, #e5f4ec 52%, #d8eedf 100%);
      box-shadow: 0 10px 20px rgba(37, 89, 70, 0.13);
      transform: translateY(-2px);

      span {
        background: t.$color-primary;
        color: #fff;
        border-color: t.$color-primary;
        box-shadow: 0 4px 10px rgba(37, 89, 70, 0.3);
      }

      p {
        color: t.$color-primary;
      }
    }

    &--completed {
      border-color: #bfdccc;
      background: linear-gradient(145deg, #ffffff 0%, #edf8f2 100%);

      span {
        background: linear-gradient(145deg, #e0f2e8 0%, #d2eada 100%);
        color: #255946;
        border-color: #b8d9c7;
      }

      &:hover:not(:disabled) {
        border-color: #9ec7b1;
        transform: translateY(-1px);
        box-shadow: 0 8px 18px rgba(37, 89, 70, 0.1);
      }
    }

    &--locked {
      opacity: 0.74;
      border-color: #e6e6e6;
      background: linear-gradient(145deg, #ffffff 0%, #f6f6f6 100%);

      &::before {
        opacity: 0.35;
      }
    }
  }

  &__card {
    border-radius: 14px;
    border: 1px solid #ececec;
    padding: 16px;

    h3 {
      margin: 0 0 14px;
      font-family: t.$font-heading;
      font-size: 22px;
      line-height: 28px;
      color: #255946;
      font-weight: 700;
    }
  }

  &__grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 0 14px;
  }

  &__grid--single {
    grid-template-columns: 1fr;
  }

  &__full {
    grid-column: 1 / -1;
  }

  &__textarea {
    width: 100%;
    min-height: 120px;
    border: 1px solid t.$color-border;
    border-radius: t.$radius-md;
    padding: 12px 14px;
    font-family: t.$font-body;
    font-size: 16px;
    color: #1a1a1a;
    resize: vertical;
    outline: none;
    transition: border-color 0.2s, box-shadow 0.2s;

    &:focus {
      border-color: t.$color-primary-hover;
      box-shadow: 0 0 0 3px rgba(2, 130, 83, 0.12);
    }
  }

  &__select-add {
    display: grid;
    grid-template-columns: minmax(0, 1fr) 40px;
    gap: 8px;
    align-items: start;
  }

  &__plus-btn {
    height: 40px;
    border-radius: 10px;
    border: 1px solid #d7e7df;
    background: #edf6f1;
    color: t.$color-primary;
    transition: all 0.3s ease;
    display: grid;
    place-items: center;

    svg {
      width: 18px;
      height: 18px;
      stroke: currentColor;
      stroke-width: 2;
      stroke-linecap: round;
    }

    &:hover {
      border-color: t.$color-primary;
      background: #dff2e9;
    }
  }

  &__field-note {
    margin: 6px 0 0;
    color: #6a6a6a;
    font-size: 13px;
    line-height: 18px;
  }

  &__map-btn {
    width: 100%;
    min-height: 42px;
    border: 1px solid #d7e7df;
    border-radius: 12px;
    background: #edf6f1;
    color: t.$color-primary;
    font-family: t.$font-heading;
    font-size: 14px;
    font-weight: 700;
    transition: all 0.3s ease;

    &:hover {
      border-color: t.$color-primary;
      background: #e2f3eb;
    }
  }

  &__schedule {
    display: flex;
    flex-direction: column;
    gap: 10px;
  }

  &__schedule-row {
    display: grid;
    grid-template-columns: minmax(0, 1fr) minmax(0, 1.2fr);
    gap: 10px;
    align-items: stretch;
  }

  &__day-pill {
    border: 1px solid #d7e7df;
    border-radius: 12px;
    background: #edf6f1;
    color: #255946;
    min-height: 62px;
    padding: 10px 12px;
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    justify-content: center;
    gap: 2px;
    text-align: left;
    transition: all 0.25s ease;

    strong {
      font-family: t.$font-heading;
      font-size: 15px;
      line-height: 18px;
      font-weight: 700;
      color: #373737;
    }

    em {
      font-size: 12px;
      line-height: 15px;
      color: #5d5c5c;
      font-style: normal;
    }

    &--off {
      background: #f6f6f6;
      border-color: #e2e2e2;
      color: #6a6a6a;
    }
  }

  &__time-pills {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 8px;
  }

  &__time-pill {
    border: 1px solid #d7e7df;
    border-radius: 12px;
    min-height: 62px;
    padding: 10px 12px;
    background: #f6fbf8;
    display: flex;
    flex-direction: column;
    justify-content: center;
    gap: 6px;

    span {
      font-size: 12px;
      line-height: 14px;
      color: #6a6a6a;
      font-family: t.$font-heading;
      font-weight: 600;
    }

    input {
      border: 1px solid #d8d8d8;
      border-radius: 8px;
      min-height: 30px;
      padding: 4px 8px;
      font-family: t.$font-body;
      font-size: 14px;
      color: #373737;
      outline: none;
      transition: border-color 0.2s ease;
      appearance: none;
      -webkit-appearance: none;

      &:focus {
        border-color: t.$color-primary;
      }

      &:disabled {
        background: #f5f5f5;
        color: #b1b1b1;
      }
    }
  }

  &__address-preview {
    margin-top: 8px;
    border-radius: 12px;
    border: 1px solid #d7e7df;
    background: #edf6f1;
    color: #255946;
    font-size: 14px;
    line-height: 20px;
    padding: 10px 12px;

    &--empty {
      border-color: #e6e6e6;
      background: #fafafa;
      color: #6a6a6a;
    }
  }

  &__hidden-file {
    display: none;
  }

  &__upload-card {
    border: 1px dashed #cfd6d3;
    border-radius: 14px;
    background: linear-gradient(180deg, #ffffff 0%, #f9fcfb 100%);
    padding: 14px;
    display: grid;
    grid-template-columns: auto 1fr auto;
    gap: 12px;
    align-items: center;
    margin-bottom: 10px;

    strong {
      font-family: t.$font-heading;
      font-size: 15px;
      color: #373737;
      font-weight: 700;
    }

    p {
      margin: 4px 0 0;
      color: #6a6a6a;
      font-size: 13px;
      line-height: 18px;
    }

    &--preview {
      border-color: #b8dacb;
    }

    &--disabled {
      opacity: 0.65;
    }
  }

  &__upload-icon {
    width: 44px;
    height: 44px;
    border-radius: 12px;
    background: #edf6f1;
    display: grid;
    place-items: center;

    svg {
      width: 22px;
      height: 22px;
      stroke: t.$color-primary;
      stroke-width: 1.8;
      stroke-linecap: round;
      stroke-linejoin: round;
    }
  }

  &__files {
    display: flex;
    flex-direction: column;
    gap: 8px;
    margin-bottom: 14px;
  }

  &__file {
    min-height: 38px;
    border-radius: 10px;
    border: 1px solid #ececec;
    background: #fff;
    padding: 8px 10px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;

    span {
      color: #373737;
      font-size: 13px;
      text-overflow: ellipsis;
      overflow: hidden;
      white-space: nowrap;
    }
  }

  &__file-right {
    display: flex;
    align-items: center;
    gap: 10px;

    span {
      color: #5d5c5c;
      font-size: 12px;
      min-width: 36px;
      text-align: right;
    }

    button {
      border: none;
      background: transparent;
      color: #ff6144;
      font-family: t.$font-heading;
      font-size: 13px;
      cursor: pointer;
    }
  }

  &__duration-grid {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 0 12px;
  }

  &__unit-tabs {
    margin-top: 8px;
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 6px;
  }

  &__unit-tab {
    min-height: 34px;
    border: 1px solid #dfdfdf;
    border-radius: 10px;
    background: #f7f7f7;
    color: #5d5c5c;
    font-family: t.$font-heading;
    font-size: 12px;
    font-weight: 600;
    transition: all 0.2s ease;

    &--active {
      border-color: t.$color-primary;
      background: #edf6f1;
      color: t.$color-primary;
    }
  }

  &__checkboxes {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 10px 14px;
    margin: 4px 0 14px;
  }

  &__actions {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 10px;
    flex-wrap: wrap;
  }

  &__submit-group {
    margin-left: auto;
    display: flex;
    align-items: center;
    gap: 10px;
  }

  &__primary-btn,
  &__ghost-btn,
  &__white-btn {
    min-height: 40px;
    border-radius: 12px;
    font-family: t.$font-heading;
    font-size: 14px;
    font-weight: 600;
    padding: 0 14px;
    transition: all 0.3s ease;
    display: inline-flex;
    align-items: center;
    justify-content: center;

    &:disabled {
      opacity: 0.6;
      cursor: not-allowed;
    }
  }

  &__primary-btn {
    border: 1px solid t.$color-primary;
    background: t.$color-primary;
    color: #fff;

    &:hover:not(:disabled) {
      border-color: t.$color-primary-hover;
      background: t.$color-primary-hover;
    }
  }

  &__ghost-btn,
  &__white-btn {
    border: 1px solid #dfdfdf;
    background: #fff;
    color: #373737;

    &:hover:not(:disabled) {
      border-color: t.$color-primary;
      color: t.$color-primary;
    }
  }

  &__white-btn {
    border-color: #d7e7df;
  }

  &__modal-overlay {
    position: fixed;
    inset: 0;
    z-index: 140;
    background: rgba(0, 0, 0, 0.42);
    display: grid;
    place-items: center;
    padding: 12px;
    overflow-y: auto;
  }

  &__modal-overlay--map {
    z-index: 160;
  }

  &__modal {
    width: min(920px, calc(100vw - 24px));
    border-radius: 16px;
    background: #fff;
    box-shadow: 0 16px 40px rgba(52, 52, 53, 0.2);
    padding: 20px;
    max-height: calc(100vh - 24px);
    overflow-y: auto;
  }

  &__modal--compact {
    width: min(540px, calc(100vw - 24px));
  }

  &__modal {
    h3 {
      margin: 0 0 12px;
      font-family: t.$font-heading;
      font-size: 22px;
      font-weight: 700;
      color: #373737;
    }
  }

  &__modal-actions {
    margin-top: 10px;
    display: flex;
    justify-content: flex-end;
    gap: 8px;

    &--right {
      justify-content: flex-end;
    }
  }

  &__map-modal {
    width: min(1100px, calc(100vw - 24px));
    border-radius: 16px;
    background: #fff;
    box-shadow: 0 16px 40px rgba(52, 52, 53, 0.2);
    padding: 18px;
    display: flex;
    flex-direction: column;
    gap: 10px;
    max-height: calc(100vh - 24px);
    overflow-y: auto;
    overflow-x: visible;
  }

  &__map-head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 10px;

    h3 {
      margin: 0;
      font-family: t.$font-heading;
      font-size: 24px;
      line-height: 28px;
      font-weight: 700;
      color: #373737;
    }
  }

  &__map-close {
    width: 36px;
    height: 36px;
    border-radius: 10px;
    border: 1px solid #e0e0e0;
    background: #fff;
    color: #6a6a6a;
    font-size: 24px;
    line-height: 1;
    display: inline-flex;
    align-items: center;
    justify-content: center;
  }

  &__map-search {
    position: relative;
    z-index: 30;

    &-form {
      width: 100%;
    }
  }

  &__map-suggestions {
    position: absolute;
    top: calc(100% + 6px);
    left: 0;
    right: 0;
    z-index: 40;
    background: #fff;
    border: 1px solid #e5e5e5;
    border-radius: 12px;
    max-height: 210px;
    overflow: auto;
    box-shadow: 0 10px 20px rgba(52, 52, 53, 0.15);
    display: flex;
    flex-direction: column;
    gap: 2px;
    padding: 6px;

    button {
      border: none;
      border-radius: 8px;
      background: transparent;
      text-align: left;
      padding: 8px 10px;
      color: #373737;
      font-size: 13px;
      line-height: 18px;
      transition: background 0.2s ease;

      &:hover {
        background: #edf6f1;
      }
    }
  }

  &__map-canvas {
    width: 100%;
    min-height: 420px;
    border-radius: 14px;
    border: 1px solid #dde5e0;
    overflow: hidden;
    background: #f1f5f3;
    position: relative;
    z-index: 1;
  }

  &__map-meta {
    display: block;
    border-radius: 12px;
    border: 1px solid #d7e7df;
    padding: 12px 14px;
    background: #edf6f1;

    p {
      margin: 0;
      display: flex;
      flex-direction: column;
      gap: 2px;
      font-size: 14px;
      line-height: 20px;
      color: #255946;
    }

    strong {
      color: #255946;
      font-family: t.$font-heading;
      font-size: 13px;
      line-height: 16px;
    }
  }

  &__result-modal {
    width: min(520px, calc(100vw - 24px));
    margin: 0 auto;
    border-radius: 16px;
    border: 1px solid #ebebeb;
    background: #fff;
    box-shadow: 0 16px 40px rgba(52, 52, 53, 0.2);
    text-align: center;
    padding: 26px 20px 20px;
    max-height: calc(100vh - 24px);
    overflow-y: auto;

    h3 {
      margin: 14px 0 8px;
      font-family: t.$font-heading;
      font-size: 24px;
      line-height: 30px;
      font-weight: 700;
      color: #373737;
    }

    p {
      margin: 0;
      color: #6a6a6a;
      font-size: 15px;
      line-height: 22px;
    }
  }

  &__result-icon {
    width: 76px;
    height: 76px;
    margin: 0 auto;
    border-radius: 50%;
    background: #edf6f1;
    display: grid;
    place-items: center;

    svg {
      width: 36px;
      height: 36px;
      stroke: t.$color-primary;
      stroke-width: 1.8;
      stroke-linecap: round;
      stroke-linejoin: round;
    }
  }
}

:deep(.listing-create__map-marker) {
  background: transparent;
  border: none;
}

:deep(.listing-create__map-marker span) {
  position: relative;
  display: block;
  width: 18px;
  height: 18px;
  border-radius: 50%;
  background: #255946;
  border: 3px solid #fff;
  box-shadow: 0 4px 12px rgba(37, 89, 70, 0.35);
}

:deep(.listing-create__map-marker span::after) {
  content: '';
  position: absolute;
  left: 50%;
  bottom: -8px;
  width: 8px;
  height: 8px;
  transform: translateX(-50%) rotate(45deg);
  background: #255946;
}

.listing-create-fade-enter-active,
.listing-create-fade-leave-active,
.listing-step-enter-active,
.listing-step-leave-active,
.modal-fade-enter-active,
.modal-fade-leave-active {
  transition: opacity 0.42s cubic-bezier(0.22, 1, 0.36, 1), transform 0.42s cubic-bezier(0.22, 1, 0.36, 1), filter 0.42s ease;
}

.listing-create-fade-enter-from,
.listing-create-fade-leave-to,
.listing-step-enter-from,
.listing-step-leave-to,
.modal-fade-enter-from,
.modal-fade-leave-to {
  opacity: 0;
  transform: translateY(10px);
  filter: blur(1px);
}

.listing-step-enter-from {
  transform: translateX(14px) translateY(8px);
}

.listing-step-leave-to {
  transform: translateX(-14px) translateY(-8px);
}

@media (max-width: 1100px) {
  .listing-create {
    &__steps {
      grid-template-columns: repeat(3, minmax(0, 1fr));
    }

    &__duration-grid {
      grid-template-columns: 1fr;
    }

    &__upload-card {
      grid-template-columns: 1fr;
      text-align: left;
    }

    &__schedule-row {
      grid-template-columns: 1fr;
    }

    &__map-meta {
      grid-template-columns: 1fr;
    }
  }
}

@media (max-width: 820px) {
  .listing-create {
    &__cards,
    &__grid,
    &__checkboxes,
    &__steps {
      grid-template-columns: 1fr;
    }

    &__actions {
      flex-direction: column;
      align-items: stretch;
    }

    &__submit-group {
      margin-left: 0;
      width: 100%;
      flex-direction: column;
      align-items: stretch;
    }

    &__map-modal {
      padding: 14px;
    }

    &__map-head h3 {
      font-size: 20px;
      line-height: 24px;
    }

    &__map-canvas {
      min-height: 320px;
    }
  }
}
</style>
