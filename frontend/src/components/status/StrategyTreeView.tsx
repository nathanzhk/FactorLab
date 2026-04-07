import { useTranslation } from 'react-i18next'
import { useStrategyStore } from '@/stores/strategyStore'
import type { TreeNode } from '@/types'

function renderNode(node: Record<string, unknown>, depth = 0): JSX.Element {
  const indent = depth * 12
  const typed = node as unknown as TreeNode

  if (typed.type === 'logical') {
    return (
      <div style={{ paddingLeft: indent }}>
        <span className="font-mono text-xs font-semibold text-primary">
          {typed.operator}
        </span>
        {typed.children.map((child, i) => (
          <div key={`${typed.id}-${i}`}>
            {renderNode(child as unknown as Record<string, unknown>, depth + 1)}
          </div>
        ))}
      </div>
    )
  }

  if (typed.type === 'comparison') {
    return (
      <div style={{ paddingLeft: indent }} className="font-mono text-xs">
        <span className="text-foreground/70">{typed.indicator_type}</span>
        <span className="text-muted-foreground">
          {' '}{typed.output} {typed.operator}{' '}
        </span>
        <span className="text-foreground">{typed.threshold}</span>
      </div>
    )
  }

  // Fallback for raw dict trees from backend
  if ('operator' in node && 'children' in node) {
    const children = node.children as Record<string, unknown>[]
    return (
      <div style={{ paddingLeft: indent }}>
        <span className="font-mono text-xs font-semibold text-primary">
          {String(node.operator)}
        </span>
        {children.map((child, i) => (
          <div key={i}>{renderNode(child, depth + 1)}</div>
        ))}
      </div>
    )
  }

  if ('indicator' in node) {
    const ind = node.indicator as Record<string, unknown>
    return (
      <div style={{ paddingLeft: indent }} className="font-mono text-xs">
        <span className="text-foreground/70">{String(ind.type ?? node.indicator)}</span>
        <span className="text-muted-foreground">
          {' '}{String(node.output)} {String(node.operator)}{' '}
        </span>
        <span className="text-foreground">{String(node.threshold)}</span>
      </div>
    )
  }

  return <div style={{ paddingLeft: indent }} className="text-xs text-muted-foreground">...</div>
}

export function StrategyTreeView() {
  const { t } = useTranslation()
  const buyTree = useStrategyStore((s) => s.buyTree)
  const sellTree = useStrategyStore((s) => s.sellTree)

  const hasTree = buyTree || sellTree

  return (
    <div className="space-y-2">
      <h3 className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
        {t('status.strategy')}
      </h3>
      {!hasTree ? (
        <p className="text-xs text-muted-foreground">{t('status.noStrategy')}</p>
      ) : (
        <div className="space-y-3">
          {buyTree && (
            <div>
              <div className="mb-1 text-xs font-medium text-success">
                {t('status.buyConditions')}
              </div>
              {renderNode(buyTree.root ? (buyTree.root as Record<string, unknown>) : buyTree)}
            </div>
          )}
          {sellTree && (
            <div>
              <div className="mb-1 text-xs font-medium text-danger">
                {t('status.sellConditions')}
              </div>
              {renderNode(sellTree.root ? (sellTree.root as Record<string, unknown>) : sellTree)}
            </div>
          )}
        </div>
      )}
    </div>
  )
}
