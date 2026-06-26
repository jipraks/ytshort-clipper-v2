import type { NotificationResponse } from "@/hooks/notificationCheck";

const AUTOKLIP_URL = "https://api.ytclip.org/webhook/yt-clipper/autoklip";

/** Fetch the AutoKlip.AI promo payload (same shape as the startup notification). */
export async function fetchAutoklip(): Promise<NotificationResponse | null> {
  try {
    const res = await fetch(AUTOKLIP_URL);
    if (!res.ok) return null;
    const data: NotificationResponse = await res.json();
    if (data?.message) return data;
    return null;
  } catch {
    return null;
  }
}
