const apiBaseUrl = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

export async function investigateCluster() {
  const response = await fetch(`${apiBaseUrl}/investigate`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    credentials: "include",
  });

  if (!response.ok) {
    throw new Error("Unable to complete investigation.");
  }

  return response.json();
}
