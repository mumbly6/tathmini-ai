import { openDB } from "idb";
import type { AssessmentPayload } from "./types";

let dbPromise: ReturnType<typeof openDB> | undefined;

function getDatabase() {
  if (typeof window === "undefined") {
    throw new Error("Offline storage is only available in the browser.");
  }
  dbPromise ??= openDB("tathmini-ai", 1, {
    upgrade(db) {
      db.createObjectStore("observations", { keyPath: "id", autoIncrement: true });
    }
  });
  return dbPromise;
}

export async function enqueueObservation(payload: AssessmentPayload): Promise<void> {
  const db = await getDatabase();
  await db.add("observations", { payload, queuedAt: new Date().toISOString() });
}

export async function pendingObservations(): Promise<unknown[]> {
  const db = await getDatabase();
  return db.getAll("observations");
}
