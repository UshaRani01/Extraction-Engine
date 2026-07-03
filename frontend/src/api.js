const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

export async function verifyDocuments({ invoice, purchaseOrder, deliveryNote }) {
  const formData = new FormData();
  formData.append("invoice", invoice);
  formData.append("purchase_order", purchaseOrder);
  formData.append("delivery_note", deliveryNote);

  const response = await fetch(`${API_BASE}/v1/verify`, {
    method: "POST",
    body: formData,
  });

  if (!response.ok) {
    const msg = await response.text();
    throw new Error(msg || "Verification failed");
  }
  return response.json();
}

export async function listRuns() {
  const response = await fetch(`${API_BASE}/v1/runs`);
  if (!response.ok) {
    throw new Error("Failed to load runs");
  }
  return response.json();
}
