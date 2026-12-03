export type HealthResponse = { status: string };

// backend の /health を呼び、結果を返す。取得できなかったときは null を返す
export async function getHealth(): Promise<HealthResponse | null> {
  const apiBaseUrl = process.env.API_BASE_URL ?? "http://localhost:8000";
  try {
    const res = await fetch(`${apiBaseUrl}/health`, { cache: "no-store" });
    if (!res.ok) return null;
    return (await res.json()) as HealthResponse;
  } catch {
    return null; // backend が起動していないときなど
  }
}
