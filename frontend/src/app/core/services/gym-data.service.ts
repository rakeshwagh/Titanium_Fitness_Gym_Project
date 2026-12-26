import { Injectable } from '@angular/core';
import gymData from '../data/gym-data.json';
import { GymLocation, MembershipPlan, TrainingBatch } from '../models/gym.models';

@Injectable({ providedIn: 'root' })
export class GymDataService {
  get plans(): MembershipPlan[] { return gymData.plans as MembershipPlan[]; }
  get locations(): GymLocation[] { return gymData.locations as GymLocation[]; }
  get batches(): TrainingBatch[] { return gymData.batches as TrainingBatch[]; }
  get gym() { return gymData.gym; }
}
