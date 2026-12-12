import type { Plan } from '../plan'
import { decisionsByTopic, tabOf } from '../viewModels'
import { Prose } from '../Prose'

interface Props {
  plan: Plan
  /** Show the element a decision targets: its tab, highlighted. */
  onShow: (target: string) => void
}

/** Settled decisions from `decisions.md`, grouped by topic with links to their target elements. */
export function DecisionsTab({ plan, onShow }: Props) {
  return decisionsByTopic(plan).map((group) => (
    <div key={group.topic} className="group">
      <h2>{group.topic}</h2>
      <ul className="rows">
        {group.decisions.map((item) => (
          <li key={item.id} data-element-id={item.id}>
            <strong>
              <Prose text={item.decision} />
            </strong>
            <span className="reason">
              <Prose text={item.choice} />
            </span>
            <span className="targets">
              {item.targets.map((target) => {
                const targetTab = tabOf(plan, target)
                return (
                  <button
                    key={target}
                    className="link"
                    disabled={targetTab === null}
                    onClick={() => targetTab && onShow(target)}
                  >
                    {target}
                  </button>
                )
              })}
            </span>
          </li>
        ))}
      </ul>
    </div>
  ))
}
