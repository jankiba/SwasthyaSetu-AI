import React from 'react'
import { theme } from '../../theme'

interface Column<T> {
  key: string
  header: string
  render?: (value: unknown, row: T) => React.ReactNode
  width?: string
}

interface TableProps<T> {
  columns: Column<T>[]
  data: T[]
  rowKey: (row: T) => string | number
  rowStyle?: (row: T) => React.CSSProperties
  emptyMessage?: string
}

export function Table<T>({ columns, data, rowKey, rowStyle, emptyMessage = 'No data available' }: TableProps<T>) {
  return (
    <div style={{ overflowX: 'auto', width: '100%' }}>
      <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: theme.font.sizes.sm }}>
        <thead>
          <tr>
            {columns.map(col => (
              <th
                key={col.key}
                style={{
                  padding: '10px 14px',
                  textAlign: 'left',
                  fontWeight: 600,
                  color: theme.colors.textMuted,
                  background: theme.colors.surfaceAlt,
                  borderBottom: `1px solid ${theme.colors.border}`,
                  width: col.width,
                  whiteSpace: 'nowrap',
                }}
              >
                {col.header}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {data.length === 0 ? (
            <tr>
              <td
                colSpan={columns.length}
                style={{ textAlign: 'center', padding: '32px', color: theme.colors.textMuted }}
              >
                {emptyMessage}
              </td>
            </tr>
          ) : (
            data.map(row => (
              <tr
                key={rowKey(row)}
                style={{
                  borderBottom: `1px solid ${theme.colors.border}`,
                  transition: 'background 0.1s',
                  ...rowStyle?.(row),
                }}
                onMouseEnter={e => {
                  if (!rowStyle?.(row)) (e.currentTarget as HTMLTableRowElement).style.background = theme.colors.surfaceAlt
                }}
                onMouseLeave={e => {
                  if (!rowStyle?.(row)) (e.currentTarget as HTMLTableRowElement).style.background = ''
                }}
              >
                {columns.map(col => (
                  <td
                    key={col.key}
                    style={{ padding: '10px 14px', color: theme.colors.text, verticalAlign: 'middle' }}
                  >
                    {col.render
                      ? col.render((row as Record<string, unknown>)[col.key], row)
                      : String((row as Record<string, unknown>)[col.key] ?? '')}
                  </td>
                ))}
              </tr>
            ))
          )}
        </tbody>
      </table>
    </div>
  )
}
