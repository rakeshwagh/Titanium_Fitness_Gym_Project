export interface MembershipPlan {
  id: string;
  name: string;
  category: string;
  durationMonths: number;
  durationLabel: string;
  price: number;
  description: string;
  features: string[];
}

export interface GymLocation {
  id: string;
  name: string;
  address: string;
}

export interface TrainingBatch {
  id: string;
  locationId: string;
  name: string;
  timing: string;
  trainer: string;
  availableSeats: number;
}

export interface CustomerDetails {
  fullName: string;
  phone: string;
  email: string;
}
