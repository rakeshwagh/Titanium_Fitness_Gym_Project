import { Injectable } from '@angular/core';
import { BookingDraft } from './booking.service';
import { GymDataService } from './gym-data.service';

@Injectable({ providedIn: 'root' })
export class NotificationService {
  constructor(private gymData: GymDataService) {}

  createOwnerChatUrl(booking: BookingDraft, membershipId: string): string {
    const plan = this.gymData.plans.find(p => p.id === booking.planId);
    const location = this.gymData.locations.find(l => l.id === booking.locationId);
    const batch = this.gymData.batches.find(b => b.id === booking.batchId);

    const message = [
      `New membership enquiry - ${this.gymData.gym.name}`,
      `Membership ID: ${membershipId}`,
      `Name: ${booking.customer.fullName}`,
      `Phone: ${booking.customer.phone}`,
      `Email: ${booking.customer.email || 'Not provided'}`,
      `Plan: ${plan?.name ?? 'Unknown'} (${plan?.durationMonths ?? '-'} months)`,
      `Plan amount: ₹${plan?.price ?? '-'}`,
      `Location: ${location?.name ?? '-'}`,
      `Batch: ${batch?.name ?? '-'}`,
      `Timing: ${batch?.timing ?? '-'}`,
      `Trainer: ${batch?.trainer ?? '-'}`,
      'Payment: DEMO PAYMENT - NO REAL MONEY COLLECTED'
    ].join('\n');

    const number = this.gymData.gym.whatsappNumber;
    if (!/^91\d{10}$/.test(number)) {
      throw new Error('Set a valid WhatsApp number in gym-data.json before testing WhatsApp.');
    }
    return `https://wa.me/${number}?text=${encodeURIComponent(message)}`;
  }
}
