import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { inject } from '@angular/core';
import { Router } from '@angular/router';
import { GymDataService } from '../../core/services/gym-data.service';
import { BookingService } from '../../core/services/booking.service';

@Component({
  standalone: true,
  selector: 'app-membership',
  imports: [CommonModule, ReactiveFormsModule],
  template: `
    <section class="page-heading">
      <div class="container"><p class="eyebrow">TAKE THE FIRST STEP</p><h1>CHOOSE YOUR <span>COMMITMENT.</span></h1><p class="muted-copy">Select a plan, choose your training batch, and tell us how to reach you.</p></div>
    </section>
    <section class="section-pad pt-4">
      <div class="container">
        <form [formGroup]="form" (ngSubmit)="continueToCheckout()">
          <div class="row g-4">
            <div class="col-lg-7">
              <h2 class="form-section-title">01 / SELECT A MEMBERSHIP</h2>
              <div class="row g-3">
                <div class="col-md-6" *ngFor="let plan of data.plans">
                  <label class="plan-card w-100" [class.selected]="form.controls.planId.value === plan.id">
                    <input type="radio" formControlName="planId" [value]="plan.id">
                    <span class="plan-duration">{{ plan.category | uppercase }} · {{ plan.durationLabel }}</span>
                    <span class="plan-name">{{ plan.name }}</span>
                    <span class="plan-price">₹{{ plan.price | number }}</span>
                    <span class="plan-desc">{{ plan.description }}</span>
                    <span class="plan-check"><i class="bi" [class.bi-check-circle-fill]="form.controls.planId.value === plan.id" [class.bi-circle]="form.controls.planId.value !== plan.id"></i></span>
                  </label>
                </div>
              </div>

              <h2 class="form-section-title mt-5">02 / CHOOSE YOUR TRAINING</h2>
              <div class="form-panel">
                <label class="form-label">Gym location</label>
                <select class="form-select form-control-dark" formControlName="locationId">
                  <option value="">Select location</option>
                  <option *ngFor="let loc of data.locations" [value]="loc.id">{{ loc.name }}</option>
                </select>
                <p class="field-note location-address" *ngIf="selectedLocation">{{ selectedLocation.address }}</p>
                <label class="form-label mt-3">Batch and timing</label>
                <select class="form-select form-control-dark" formControlName="batchId">
                  <option value="">Select batch</option>
                  <option *ngFor="let batch of availableBatches" [value]="batch.id">{{ batch.name }} · {{ batch.timing }} · {{ batch.trainer }}</option>
                </select>
                <p class="field-note" *ngIf="availableBatches.length === 0">
                  {{ form.controls.locationId.value ? 'No batches are currently listed for this location. Please contact the gym to enquire.' : 'Choose a location to view available batches.' }}
                </p>
              </div>

              <h2 class="form-section-title mt-5">03 / YOUR DETAILS</h2>
              <div class="form-panel">
                <div class="mb-3"><label class="form-label">Full name *</label><input class="form-control form-control-dark" formControlName="fullName" placeholder="Enter your full name"></div>
                <div class="row g-3">
                  <div class="col-md-6"><label class="form-label">Mobile number *</label><input class="form-control form-control-dark" formControlName="phone" placeholder="10-digit mobile number" inputmode="numeric"></div>
                  <div class="col-md-6"><label class="form-label">Email address</label><input class="form-control form-control-dark" formControlName="email" placeholder="you@example.com"></div>
                </div>
                <p class="field-note mt-3">Your details will be used to prepare the membership enquiry.</p>
              </div>
            </div>

            <div class="col-lg-5">
              <div class="summary-card sticky-lg-top">
                <p class="eyebrow">YOUR SELECTION</p><h3>Membership summary</h3>
                <div class="summary-row"><span>Plan</span><strong>{{ selectedPlan?.name || 'Not selected' }}</strong></div>
                <div class="summary-row"><span>Duration</span><strong>{{ selectedPlan?.durationLabel || '—' }}</strong></div>
                <div class="summary-row"><span>Location</span><strong>{{ selectedLocation?.name || 'Not selected' }}</strong></div>
                <div class="summary-row"><span>Batch</span><strong>{{ selectedBatch?.timing || 'Not selected' }}</strong></div>
                <div class="summary-total"><span>Plan amount</span><strong>₹{{ selectedPlan?.price || 0 | number }}</strong></div>
                <div class="info-note"><i class="bi bi-info-circle"></i> No online payment is collected here. Submit to register your membership enquiry.</div>
                <div class="alert alert-warning mt-3 mb-0" role="alert" *ngIf="showValidationMessage">
                  Please complete the required fields and correct any invalid details before continuing.
                </div>
                <button class="btn btn-yellow w-100 mt-3" type="submit">Continue to checkout <i class="bi bi-arrow-right"></i></button>
                <p class="field-note text-center mt-3 mb-0">Fields marked * are required.</p>
              </div>
            </div>
          </div>
        </form>
      </div>
    </section>
  `
})
export class MembershipComponent {
  private fb = inject(FormBuilder);

  form = this.fb.group({
    planId: ['', Validators.required],
    locationId: ['', Validators.required],
    batchId: ['', Validators.required],
    fullName: ['', [Validators.required, Validators.minLength(2)]],
    phone: ['', [Validators.required, Validators.pattern(/^[6-9]\d{9}$/)]],
    email: ['', [Validators.email]]
  });
  showValidationMessage = false;

  get availableBatches() {
    const locationId = this.form.controls.locationId.value;
    return this.data.batches.filter(b => b.locationId === locationId);
  }
  get selectedPlan() { return this.data.plans.find(p => p.id === this.form.controls.planId.value); }
  get selectedLocation() { return this.data.locations.find(l => l.id === this.form.controls.locationId.value); }
  get selectedBatch() { return this.data.batches.find(b => b.id === this.form.controls.batchId.value); }

  constructor(public data: GymDataService, private booking: BookingService, private router: Router) {
    this.form.controls.locationId.valueChanges.subscribe(() => this.form.controls.batchId.setValue(''));
  }

  continueToCheckout() {
    if (this.form.invalid) {
      this.showValidationMessage = true;
      this.form.markAllAsTouched();
      return;
    }
    this.showValidationMessage = false;
    const v = this.form.getRawValue();
    this.booking.save({
      planId: v.planId!,
      locationId: v.locationId!,
      batchId: v.batchId!,
      customer: { fullName: v.fullName!, phone: v.phone!, email: v.email ?? '' }
    });
    this.router.navigate(['/checkout']);
  }
}
