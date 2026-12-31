import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterLink } from '@angular/router';
import { BookingService } from '../../core/services/booking.service';
import { GymDataService } from '../../core/services/gym-data.service';
import { MembershipApiService } from '../../core/services/membership-api.service';
import { NotificationService } from '../../core/services/notification.service';

@Component({
  standalone: true,
  selector: 'app-checkout',
  imports: [CommonModule, RouterLink],
  template: `
    <section class="page-heading"><div class="container"><p class="eyebrow">FINAL STEP</p><h1>MEMBERSHIP <span>CHECKOUT.</span></h1><p class="muted-copy">Review your selection and submit your membership registration.</p></div></section>
    <section class="section-pad pt-4">
      <div class="container">
        <div class="checkout-card mx-auto" *ngIf="bookingData; else noBooking">
          <div class="checkout-icon"><i class="bi bi-shield-check"></i></div>
          <h2>Review your membership</h2>
          <p class="muted-copy">No online payment is collected during registration. Payment will be confirmed directly with the gym.</p>
          <div class="summary-row"><span>Customer</span><strong>{{ bookingData.customer.fullName }}</strong></div>
          <div class="summary-row"><span>Mobile</span><strong>{{ bookingData.customer.phone }}</strong></div>
          <div class="summary-row"><span>Membership</span><strong>{{ plan?.name }} · {{ plan?.durationLabel }}</strong></div>
          <div class="summary-row"><span>Training batch</span><strong>{{ batch?.timing }}</strong></div>
          <div class="summary-total"><span>Plan amount</span><strong>₹{{ plan?.price | number }}</strong></div>
          <div class="info-note mt-3"><i class="bi bi-exclamation-triangle"></i> PAYMENT PENDING — NO ONLINE PAYMENT HAS BEEN COLLECTED.</div>
          <button class="btn btn-yellow btn-lg w-100 mt-4" (click)="completeRegistration()" [disabled]="processing || completed">
            <span *ngIf="!processing && !completed">Complete registration</span>
            <span *ngIf="processing">Submitting registration...</span>
            <span *ngIf="completed">Registration complete</span>
          </button>
          <div class="alert alert-success mt-3" *ngIf="completed">
            <strong>Registration saved.</strong><br>
            {{ notificationMessage }}
            <div class="mt-3 d-flex gap-2 flex-wrap">
              <a *ngIf="notificationLink" [href]="notificationLink" target="_blank" rel="noopener" class="btn btn-yellow">Open WhatsApp enquiry</a>
              <a routerLink="/" class="btn btn-dark">Return to homepage</a>
            </div>
          </div>
          <div class="alert alert-warning mt-3" *ngIf="errorMessage">{{ errorMessage }}</div>
          <a routerLink="/membership" class="back-link d-inline-block mt-3" *ngIf="!completed">← Back to membership details</a>
        </div>
        <ng-template #noBooking>
          <div class="checkout-card mx-auto text-center"><h2>No booking found</h2><p class="muted-copy">Please select a membership plan first.</p><a routerLink="/membership" class="btn btn-yellow">Choose a membership</a></div>
        </ng-template>
      </div>
    </section>
  `
})
export class CheckoutComponent {
  bookingData = this.booking.get();
  plan = this.bookingData ? this.data.plans.find(p => p.id === this.bookingData!.planId) : undefined;
  batch = this.bookingData ? this.data.batches.find(b => b.id === this.bookingData!.batchId) : undefined;
  processing = false;
  completed = false;
  errorMessage = '';
  notificationMessage = '';
  notificationLink = '';

  constructor(
    private booking: BookingService,
    public data: GymDataService,
    private membershipApi: MembershipApiService,
    private notification: NotificationService
  ) {}

  async completeRegistration() {
    if (!this.bookingData || this.processing || this.completed) return;
    this.processing = true;
    this.errorMessage = '';
    try {
      // The API stores the membership enquiry; payment is confirmed separately.
      await new Promise(resolve => setTimeout(resolve, 900));
      const registration = await this.membershipApi.register({
        name: this.bookingData.customer.fullName,
        mobile_number: `+91${this.bookingData.customer.phone}`,
        email: this.bookingData.customer.email.trim() || null,
        plan_id: this.bookingData.planId,
        location_id: this.bookingData.locationId,
        batch_id: this.bookingData.batchId,
        whatsapp_consent: false
      });
      this.notificationLink = registration.owner_notification_channel === 'manual'
        ? this.notification.createOwnerChatUrl(this.bookingData, registration.membership_id)
        : '';
      this.notificationMessage = this.getOwnerNotificationMessage(
        registration.owner_notification_channel,
        registration.owner_notification_status
      );
      this.completed = true;
    } catch (error) {
      this.errorMessage = error instanceof Error ? error.message : 'Membership registration failed.';
    } finally {
      this.processing = false;
    }
  }

  private getOwnerNotificationMessage(
    channel: 'manual' | 'disabled' | 'email' | 'whatsapp',
    status: 'manual' | 'disabled' | 'accepted' | 'failed'
  ): string {
    if (status === 'failed') {
      return 'Owner notification could not be submitted. The registration is saved; please contact the gym directly.';
    }
    if (status === 'accepted') {
      return channel === 'email'
        ? 'Owner email notification submitted.'
        : 'Owner WhatsApp notification submitted to Meta.';
    }
    if (status === 'disabled') {
      return 'Owner notifications are disabled.';
    }
    return 'To notify the gym, open WhatsApp and press Send.';
  }
}
