import { Routes } from '@angular/router';
import { HomeComponent } from './features/home/home.component';
import { MembershipComponent } from './features/membership/membership.component';
import { CheckoutComponent } from './features/checkout/checkout.component';

export const routes: Routes = [
  { path: '', component: HomeComponent },
  { path: 'membership', component: MembershipComponent },
  { path: 'checkout', component: CheckoutComponent },
  { path: '**', redirectTo: '' }
];
