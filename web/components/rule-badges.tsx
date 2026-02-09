import { Badge } from "@/components/ui/badge";

type RuleBadgesProps = {
  rules: string[];
};

export function RuleBadges({ rules }: RuleBadgesProps) {
  return (
    <div className="mb-4 flex flex-wrap gap-2">
      {rules.map((rule) => (
        <Badge key={rule} tone="neutral">
          {rule}
        </Badge>
      ))}
    </div>
  );
}
