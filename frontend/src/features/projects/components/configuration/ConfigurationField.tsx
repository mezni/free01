import type { ConfigurationField as FieldSchema } from "../../data/step-configurations";
import type { ConfigurationValue } from "../../../../types/project";

interface Props {
  field: FieldSchema;
  value: ConfigurationValue;
  onChange: (value: ConfigurationValue) => void;
}

export default function ConfigurationField({
  field,
  value,
  onChange,
}: Props) {
  const inputClassName =
    "mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100";

  return (
    <div className="space-y-1">
      {field.type === "checkbox" ? (
        <label className="flex items-center gap-3">
          <input
            type="checkbox"
            checked={Boolean(value)}
            onChange={(event) => onChange(event.target.checked)}
            className="h-4 w-4 rounded border-slate-300 text-blue-600"
          />
          <span className="text-sm font-medium text-slate-700">
            {field.label}
          </span>
        </label>
      ) : (
        <>
          <label
            htmlFor={field.name}
            className="block text-sm font-medium text-slate-700"
          >
            {field.label}
          </label>

          {field.type === "select" ? (
            <select
              id={field.name}
              value={String(value)}
              onChange={(event) => onChange(event.target.value)}
              className={inputClassName}
            >
              {field.options?.map((option) => (
                <option key={option.value} value={option.value}>
                  {option.label}
                </option>
              ))}
            </select>
          ) : field.type === "textarea" ? (
            <textarea
              id={field.name}
              rows={4}
              value={String(value)}
              placeholder={field.placeholder}
              onChange={(event) => onChange(event.target.value)}
              className={inputClassName}
            />
          ) : (
            <input
              id={field.name}
              type={field.type}
              value={String(value)}
              placeholder={field.placeholder}
              min={field.min}
              max={field.max}
              step={field.type === "number" ? "any" : undefined}
              onChange={(event) =>
                onChange(
                  field.type === "number"
                    ? event.target.value === ""
                      ? ""
                      : Number(event.target.value)
                    : event.target.value,
                )
              }
              className={inputClassName}
            />
          )}
        </>
      )}

      {field.description && (
        <p className="text-xs text-slate-500">{field.description}</p>
      )}
    </div>
  );
}