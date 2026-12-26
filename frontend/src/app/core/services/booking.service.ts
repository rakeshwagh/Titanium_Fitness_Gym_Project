import { Injectable } from '@angular/core';
import { CustomerDetails } from '../models/gym.models';

export interface BookingDraft {
  planId: string;
  locationId: string;
  batchId: string;
  customer: CustomerDetails;
}

@Injectable({ providedIn: 'root' })
export class BookingService {
  private readonly key = 'titanium-booking';

  save(booking: BookingDraft): void {
    sessionStorage.setItem(this.key, JSON.stringify(booking));
  }

  get(): BookingDraft | null {
    const value = sessionStorage.getItem(this.key);
    if (!value) return null;
    try { return JSON.parse(value) as BookingDraft; }
    catch { return null; }
  }

  clear(): void { sessionStorage.removeItem(this.key); }
}
