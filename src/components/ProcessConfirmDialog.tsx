import { useState, useEffect } from "react";
import { X, Film, AlignLeft, Quote, Image, User } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Switch } from "@/components/ui/switch";
import { Card } from "@/components/ui/card";
import { useConfigStore } from "@/stores/configStore";

export interface ProcessOptions {
  addCaptions: boolean;
  addHook: boolean;
  addWatermark: boolean;
  addCreditWatermark: boolean;
}

interface ProcessConfirmDialogProps {
  clipCount: number;
  /** Whether the source video has an original subtitle track usable for captions. */
  captionsAvailable?: boolean;
  onConfirm: (options: ProcessOptions) => void;
  onCancel: () => void;
}

export function ProcessConfirmDialog({ clipCount, captionsAvailable = true, onConfirm, onCancel }: ProcessConfirmDialogProps) {
  const { config } = useConfigStore();

  const [addCaptions, setAddCaptions] = useState(captionsAvailable);
  const [addHook, setAddHook] = useState(true);
  const [addWatermark, setAddWatermark] = useState(config.watermark.enabled);
  const [addCreditWatermark, setAddCreditWatermark] = useState(config.creditWatermark.enabled);

  // Trap Escape key
  useEffect(() => {
    const handler = (e: KeyboardEvent) => {
      if (e.key === "Escape") onCancel();
    };
    window.addEventListener("keydown", handler);
    return () => window.removeEventListener("keydown", handler);
  }, [onCancel]);

  const handleConfirm = () => {
    onConfirm({ addCaptions, addHook, addWatermark, addCreditWatermark });
  };

  const options: {
    key: keyof ProcessOptions;
    label: string;
    description: string;
    icon: React.ReactNode;
    enabled: boolean;
    onToggle: (v: boolean) => void;
    disabled?: boolean;
  }[] = [
    {
      key: "addCaptions",
      label: "Captions",
      description: captionsAvailable
        ? "Caption per kata dari subtitle asli YouTube"
        : "Tidak tersedia — video ini tidak punya subtitle asli",
      icon: <AlignLeft className="w-5 h-5 text-[var(--color-accent)]" />,
      enabled: addCaptions && captionsAvailable,
      onToggle: setAddCaptions,
      disabled: !captionsAvailable,
    },
    {
      key: "addHook",
      label: "Hook Text",
      description: "AI-generated hook shown over the opening seconds",
      icon: <Quote className="w-5 h-5 text-[var(--color-accent)]" />,
      enabled: addHook,
      onToggle: setAddHook,
    },
    {
      key: "addWatermark",
      label: "Logo Watermark",
      description: "Overlay a logo image on each clip",
      icon: <Image className="w-5 h-5 text-[var(--color-accent)]" />,
      enabled: addWatermark,
      onToggle: setAddWatermark,
    },
    {
      key: "addCreditWatermark",
      label: "Credit Text",
      description: "Source channel credit overlay",
      icon: <User className="w-5 h-5 text-[var(--color-accent)]" />,
      enabled: addCreditWatermark,
      onToggle: setAddCreditWatermark,
    },
  ];

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-sm"
      onClick={(e) => { if (e.target === e.currentTarget) onCancel(); }}
    >
      <Card className="w-full max-w-md mx-4 p-0 overflow-hidden shadow-[var(--shadow-lg)]">
        {/* Header */}
        <div className="flex items-center justify-between px-5 py-4 border-b border-[var(--color-border-light)]">
          <div className="flex items-center gap-2">
            <Film className="w-5 h-5 text-[var(--color-accent)]" />
            <h2 className="text-lg font-semibold text-[var(--color-text-primary)]">
              Process Clips
            </h2>
          </div>
          <Button variant="ghost" size="icon" onClick={onCancel} className="h-8 w-8">
            <X className="w-4 h-4" />
          </Button>
        </div>

        {/* Body */}
        <div className="px-5 py-4 space-y-4">
          <p className="text-sm text-[var(--color-text-secondary)]">
            Processing <span className="font-semibold text-[var(--color-text-primary)]">{clipCount}</span> clip{clipCount !== 1 ? "s" : ""}. 
            Choose which enhancements to apply:
          </p>

          <div className="space-y-2">
            {options.map((opt) => (
              <div
                key={opt.key}
                className="flex items-center justify-between gap-3 p-3 rounded-[var(--radius-sm)] bg-[var(--color-bg-secondary)]"
              >
                <div className="flex items-center gap-3 min-w-0 flex-1">
                  {opt.icon}
                  <div className="min-w-0">
                    <p className="text-sm font-medium text-[var(--color-text-primary)]">
                      {opt.label}
                    </p>
                    <p className="text-xs text-[var(--color-text-muted)] truncate">
                      {opt.description}
                    </p>
                  </div>
                </div>
                <Switch checked={opt.enabled} onCheckedChange={opt.onToggle} disabled={opt.disabled} />
              </div>
            ))}
          </div>
        </div>

        {/* Footer */}
        <div className="flex gap-3 px-5 py-4 border-t border-[var(--color-border-light)] bg-[var(--color-bg-secondary)]">
          <Button variant="outline" onClick={onCancel} className="flex-1">
            Cancel
          </Button>
          <Button onClick={handleConfirm} className="flex-1 gap-2">
            <Film className="w-4 h-4" />
            Process {clipCount} Clip{clipCount !== 1 ? "s" : ""}
          </Button>
        </div>
      </Card>
    </div>
  );
}
