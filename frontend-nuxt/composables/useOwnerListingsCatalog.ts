export type ListingKind = 'apartment' | 'yacht'
export type ListingDraftStatus = 'draft' | 'moderation'

export interface ListingSelectOption {
  label: string
  value: string
}

export interface ListingDraftItem {
  id: number
  title: string
  kind: ListingKind
  status: ListingDraftStatus
  branchLabel: string
  categoryLabel: string
  pricePerDay: string
  createdAt: string
}

export function useOwnerListingsCatalog() {
  const drafts = useState<ListingDraftItem[]>('owner-listings-drafts', () => [])
  const branches = useState<ListingSelectOption[]>('owner-listings-branches', () => [])
  const categories = useState<ListingSelectOption[]>('owner-listings-categories', () => [])

  function createOption(rawName: string): ListingSelectOption {
    const name = rawName.trim()
    const normalized = name.toLowerCase().replace(/\s+/g, '_').replace(/[^\wа-яё-]/gi, '')
    return {
      label: name,
      value: `${normalized || 'value'}_${Date.now()}`,
    }
  }

  function addBranch(name: string): ListingSelectOption {
    const option = createOption(name)
    branches.value = [option, ...branches.value]
    return option
  }

  function addCategory(name: string): ListingSelectOption {
    const option = createOption(name)
    categories.value = [option, ...categories.value]
    return option
  }

  function addDraft(item: ListingDraftItem) {
    drafts.value = [item, ...drafts.value]
  }

  return {
    drafts,
    branches,
    categories,
    addBranch,
    addCategory,
    addDraft,
  }
}
