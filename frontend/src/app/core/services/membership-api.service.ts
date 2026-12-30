import { HttpClient, HttpErrorResponse } from '@angular/common/http';
import { Injectable } from '@angular/core';
import { firstValueFrom } from 'rxjs';

export interface MembershipRegistration {
  membership_id: string;
  customer_name: string;
  membership_type: string;
  membership_amount: string;
  currency: string;
  payment_status: string;
  registration_status: string;
  message: string;
  owner_notification_channel: 'manual' | 'disabled' | 'email' | 'whatsapp';
  owner_notification_status: 'manual' | 'disabled' | 'accepted' | 'failed';
}

interface ApiResponse<T> {
  success: boolean;
  message: string;
  data: T | null;
}

interface ApiError {
  message?: string;
}

@Injectable({ providedIn: 'root' })
export class MembershipApiService {
  private readonly apiUrl = '/api/v1';

  constructor(private readonly http: HttpClient) {}

  async register(booking: {
    name: string;
    mobile_number: string;
    email: string | null;
    plan_id: string;
    location_id: string;
    batch_id: string;
    whatsapp_consent: boolean;
  }): Promise<MembershipRegistration> {
    try {
      const response = await firstValueFrom(
        this.http.post<ApiResponse<MembershipRegistration>>(
          `${this.apiUrl}/memberships/register`,
          booking
        )
      );

      if (!response.success || !response.data) {
        throw new Error(response.message || 'Membership registration failed.');
      }
      return response.data;
    } catch (error) {
      if (error instanceof HttpErrorResponse) {
        const body = error.error as ApiError | null;
        throw new Error(body?.message || 'Could not register the membership. Please try again.');
      }
      throw error;
    }
  }
}
