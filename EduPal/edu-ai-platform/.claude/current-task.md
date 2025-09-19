#### `.claude/current-task.md`（每次任务更新）
```markdown
# Current Task: Tool Card Component

## Objective
Create a reusable ToolCard component for displaying AI tools

## Requirements
1. TypeScript with full type safety
2. Responsive design using Tailwind
3. Include loading skeleton
4. Support dark mode
5. Accessibility compliant

## Input Props
```typescript
interface ToolCardProps {
  id: string;
  title: string;
  description: string;
  category: string;
  usageCount: number;
  rating: number;
  onClick?: (id: string) => void;
}