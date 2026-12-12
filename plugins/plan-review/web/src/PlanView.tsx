import { useMemo, useState } from 'react'

import { COMPACT, architectureDiagram, classSides, currentShape, sideOf } from './diagram'
import { CommentLayer } from './comments/CommentLayer'
import { DiagramView } from './DiagramView'
import type { Plan, Side } from './plan'
import { ClassesTab } from './tabs/ClassesTab'
import { CriteriaTab } from './tabs/CriteriaTab'
import { DecisionsTab } from './tabs/DecisionsTab'
import { FilesTab } from './tabs/FilesTab'
import { FlowsTab } from './tabs/FlowsTab'
import { RisksTab } from './tabs/RisksTab'
import { TestsTab } from './tabs/TestsTab'
import { BrokenFilesBanner } from './BrokenFilesBanner'
import { AgentBanner } from './AgentBanner'
import { StickyHead } from './StickyHead'
import { ApprovalBar } from './ApprovalBar'
import { HEADER_ANCHORS, threadsFor } from './threadGroups'
import type { Live } from './useLive'
import { useMarkElements, useMarkRevised } from './useMarkRevised'
import { type TabId, issueLabel, tabOf, tabsFor } from './viewModels'
import { Prose } from './Prose'

/** Rows in a list scroll into view; diagram elements are already in the fitted view. */
const scrollToRow = (element: HTMLElement) =>
  element.closest('.viewport') ? undefined : element.scrollIntoView?.({ block: 'center' })

/** Diagram tabs fill the space below the tabs; the others scroll like a document. */
const DIAGRAM_TABS: TabId[] = ['classes', 'flows', 'architecture']

export function PlanView({ plan, live }: { plan: Plan; live: Live }) {
  const [active, setActive] = useState<TabId>(() => tabsFor(plan)[0].id)
  const [fullSummary, setFullSummary] = useState(false)
  const tabs = tabsFor(plan)
  const [chosenSide, setChosenSide] = useState<Side | null>(null)
  const sides = classSides(plan)
  const side = currentShape(plan)
    ? chosenSide && sides.includes(chosenSide)
      ? chosenSide
      : sides[0]
    : undefined
  const {
    threads,
    drafts,
    status,
    lastEvent,
    resend,
    refreshReview,
    revised,
    markSeen,
    approved,
    approvePlan,
    brokenFiles,
  } = live
  useMarkRevised(revised)
  // The element a test's target link points at: shown and outlined until the tab changes.
  const [focus, setFocus] = useState<string | null>(null)
  const focused = useMemo(() => new Set(focus ? [focus] : []), [focus])
  useMarkElements('focused', focused, scrollToRow)
  function show(target: string) {
    const tab = tabOf(plan, target)
    if (tab === null) return
    setActive(tab)
    setFocus(target)
    const there = sideOf(plan, target)
    if (there) setChosenSide(there)
  }
  // Memoised so a diagram is laid out once per plan, not on every render.
  const architecture = useMemo(() => architectureDiagram(plan), [plan])

  const header = (
    <header>
      <StickyHead>
        <BrokenFilesBanner errors={brokenFiles} />
        <AgentBanner status={status} lastEvent={lastEvent} onResend={resend} />
      </StickyHead>
      <div className="header-row">
        <h1 data-element-id={HEADER_ANCHORS.title}>
          {issueLabel(plan.issue.id)} {plan.issue.title}
        </h1>
        {plan.branch && <code className="branch">{plan.branch}</code>}
        <ApprovalBar
          approved={approved}
          unresolved={threadsFor(threads, plan, active).unresolved}
          drafts={drafts.length}
          onApprove={approvePlan}
        />
      </div>
      <div className="summary">
        {/* Clamped to two lines by default so the diagrams keep the height. */}
        <p data-element-id={HEADER_ANCHORS.summary} data-clamped={!fullSummary}>
          <Prose text={plan.summary} />
        </p>
        <button className="link" onClick={() => setFullSummary((full) => !full)}>
          {fullSummary ? 'Less' : 'More'}
        </button>
      </div>
      {revised.size > 0 && (
        <div role="status" className="revised-banner">
          Plan revised: {revised.size} element{revised.size === 1 ? '' : 's'} changed
          <button onClick={markSeen}>Mark as seen</button>
        </div>
      )}
    </header>
  )
  const tabList = (
    <nav role="tablist" aria-label="Plan sections">
      {tabs.map((tab) => (
        <button
          key={tab.id}
          role="tab"
          id={`tab-${tab.id}`}
          aria-selected={tab.id === active}
          aria-controls="panel"
          onClick={() => {
            setActive(tab.id)
            setFocus(null)
          }}
        >
          {tab.label}
        </button>
      ))}
    </nav>
  )

  return (
    <CommentLayer
      plan={plan}
      tab={active}
      side={side}
      threads={threads}
      drafts={drafts}
      refresh={refreshReview}
      readOnly={approved}
      header={header}
      tabs={tabList}
    >
      <section
        role="tabpanel"
        id="panel"
        aria-labelledby={`tab-${active}`}
        data-fill={DIAGRAM_TABS.includes(active)}
      >
        {active === 'criteria' && <CriteriaTab plan={plan} />}
        {active === 'decisions' && <DecisionsTab plan={plan} onShow={show} />}
        {active === 'classes' && <ClassesTab plan={plan} side={side} onSide={setChosenSide} />}
        {active === 'flows' && <FlowsTab plan={plan} focus={focus} />}
        {active === 'architecture' && (
          <DiagramView
            diagram={architecture}
            spacing={COMPACT}
            empty="No architecture in this plan."
          />
        )}
        {active === 'files' && <FilesTab plan={plan} />}
        {active === 'tests' && <TestsTab plan={plan} onShow={show} />}
        {active === 'risks' && <RisksTab plan={plan} />}
      </section>
    </CommentLayer>
  )
}
