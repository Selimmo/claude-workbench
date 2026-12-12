import example from '../../examples/plan.json'
import promptExample from '../../examples/prompt-plan.json'
import type { Plan } from './plan'
import {
  decisionsByTopic,
  filesByKind,
  issueLabel,
  risksByKind,
  tabOf,
  tabsFor,
} from './viewModels'

const plan = example as Plan
const promptPlan = promptExample as Plan

test('tabs list every section, architecture only when the plan has one', () => {
  expect(tabsFor(plan).map((t) => t.id)).toEqual([
    'classes',
    'flows',
    'architecture',
    'files',
    'tests',
    'risks',
  ])
  expect(tabsFor({ ...plan, architecture: null }).map((t) => t.id)).not.toContain('architecture')
})

test('files are grouped by kind in a fixed order, skipping empty groups', () => {
  const groups = filesByKind({ ...plan, files: plan.files.filter((f) => f.kind !== 'config') })

  expect(groups.map((g) => g.kind)).toEqual(['code', 'test', 'doc'])
  expect(groups[0].files.map((f) => f.path)).toEqual([
    'backend/src/app/core/hints.py',
    'backend/src/app/core/orchestrator.py',
    'backend/src/app/core/events.py',
    'backend/src/app/core/commands.py',
  ])
})

test("risks and questions are separated, each keeping the architect's order", () => {
  const risk = (id: string, kind: 'risk' | 'question', severity: 'low' | 'medium' | 'high') => ({
    id,
    kind,
    severity,
    text: id,
  })
  const sections = risksByKind({
    ...plan,
    risks: [
      risk('r-low', 'risk', 'low'),
      risk('q-med', 'question', 'medium'),
      risk('r-high', 'risk', 'high'),
      risk('r-low-2', 'risk', 'low'),
      risk('q-high', 'question', 'high'),
    ],
  })

  expect(sections.risks.map((r) => r.id)).toEqual(['r-low', 'r-high', 'r-low-2'])
  expect(sections.questions.map((r) => r.id)).toEqual(['q-med', 'q-high'])
})

test.each([
  ['class:HintPolicy', 'classes'],
  ['class:HintPolicy.next_level', 'classes'],
  ['rel:orch-policy', 'classes'],
  ['flow:hint', 'flows'],
  ['flow:hint/orch', 'flows'],
  ['flow:level/e2', 'flows'],
  ['arch:agent', 'architecture'],
  ['arch:agent-db', 'architecture'],
  ['file:hints', 'files'],
  ['test:3', 'tests'],
  ['risk:1', 'risks'],
])('element %s lives on the %s tab', (id, tab) => {
  expect(tabOf(plan, id)).toBe(tab)
})

test('an id not in the plan has no tab', () => {
  expect(tabOf(plan, 'class:Gone')).toBeNull()
})

test.each([
  ['42', '#42'],
  ['PROJ-123', 'PROJ-123'],
  ['add-dark-mode-2026-11-05', 'add-dark-mode-2026-11-05'],
])("issueLabel('%s') is '%s', as the CLI labels it", (id, label) => {
  expect(issueLabel(id)).toBe(label)
})

test('the criteria tab comes first, only when the plan has criteria', () => {
  expect(tabsFor(plan).map((t) => t.id)).not.toContain('criteria')
  expect(tabsFor(promptPlan)[0]).toEqual({ id: 'criteria', label: 'Acceptance criteria' })
  expect(tabOf(promptPlan, 'criterion:2')).toBe('criteria')
  expect(tabOf(promptPlan, 'criterion:99')).toBeNull()
})

test('test_decisions_tab_placement_and_grouping', () => {
  expect(tabsFor(plan).map((t) => t.id)).not.toContain('decisions')

  const decisions = [
    {
      id: 'decision:1',
      topic: 'Storage',
      decision: 'Session store',
      choice: 'Keep in memory',
      targets: ['class:HintPolicy'],
    },
    {
      id: 'decision:2',
      topic: 'Viewer',
      decision: 'Tab placement',
      choice: 'After criteria',
      targets: ['file:hints'],
    },
    {
      id: 'decision:3',
      topic: 'Storage',
      decision: 'Retention',
      choice: 'Drop on restart',
      targets: ['class:HintPolicy'],
    },
  ]

  const withDecisions = { ...plan, decisions }
  expect(tabsFor(withDecisions)[0]).toEqual({ id: 'decisions', label: 'Decisions' })

  const withBoth = { ...promptPlan, decisions }
  expect(
    tabsFor(withBoth)
      .slice(0, 3)
      .map((t) => t.id),
  ).toEqual(['criteria', 'decisions', 'classes'])
  expect(tabOf(withDecisions, 'decision:1')).toBe('decisions')

  expect(decisionsByTopic(withDecisions)).toEqual([
    { topic: 'Storage', decisions: [decisions[0], decisions[2]] },
    { topic: 'Viewer', decisions: [decisions[1]] },
  ])
})
