import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterLink } from '@angular/router';
import { GymDataService } from '../../core/services/gym-data.service';

@Component({
  selector: 'app-footer',
  standalone: true,
  imports: [CommonModule, RouterLink],
  template: `
    <footer id="contact" class="site-footer">
      <div class="container py-5">
        <div class="row g-4">
          <div class="col-lg-6">
            <div class="brand mb-3"><span class="brand-mark">T</span> TITANIUM <span class="brand-yellow">FITNESS 2.0</span></div>
            <p class="muted-copy">Strength is built one session at a time. Show up, train with purpose, and keep moving forward.</p>
          </div>
          <div class="col-lg-3">
            <h6 class="footer-heading">VISIT US</h6>
            <div *ngFor="let location of data.locations">
              <p class="muted-copy mb-1"><strong>{{ location.name }}</strong></p>
              <p class="muted-copy">{{ location.address }}</p>
            </div>
          </div>
          <div class="col-lg-3">
            <h6 class="footer-heading">GET STARTED</h6>
            <a routerLink="/membership" class="footer-link">Explore memberships <i class="bi bi-arrow-right"></i></a>
            <p class="muted-copy mt-3 mb-1"><a class="footer-link" href="tel:7899530736">7899530736</a></p>
            <p class="muted-copy mb-0"><a class="footer-link" href="tel:9686674498">9686674498</a></p>
          </div>
        </div>
        <hr class="footer-line">
        <div class="d-flex flex-wrap justify-content-between gap-2 muted-copy small">
          <span>© {{ year }} Titanium Fitness 2.0.</span>
          <span>Strength • Discipline • Performance</span>
        </div>
      </div>
    </footer>
  `
})
export class FooterComponent {
  year = new Date().getFullYear();
  constructor(public data: GymDataService) {}
}
