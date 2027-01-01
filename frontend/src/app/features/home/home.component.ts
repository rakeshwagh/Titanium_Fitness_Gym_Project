import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterLink } from '@angular/router';
import { GymDataService } from '../../core/services/gym-data.service';

@Component({
  standalone: true,
  selector: 'app-home',
  imports: [CommonModule, RouterLink],
  template: `
    <section class="hero-section">
      <div class="hero-overlay"></div>
      <div class="container hero-content">
        <p class="eyebrow"><span></span> YOUR TRAINING. YOUR TRANSFORMATION.</p>
        <h1>BUILT TO BE<br><span>STRONGER.</span></h1>
        <p class="hero-subtitle">Strength. Discipline. Performance.</p>
        <p class="hero-description">Train with purpose. Build consistency. Become stronger with every session.</p>
        <div class="d-flex flex-wrap gap-3 mt-4">
          <a routerLink="/membership" class="btn btn-yellow btn-lg">Explore memberships <i class="bi bi-arrow-up-right"></i></a>
          <a href="#about" class="btn btn-outline-light btn-lg">Discover Titanium</a>
        </div>
        <div class="hero-location"><i class="bi bi-geo-alt-fill"></i> Bannimantap, Mysuru</div>
      </div>
      <div class="hero-side-label">TITANIUM FITNESS 2.0</div>
    </section>

    <section class="stats-strip">
      <div class="container">
        <div class="row g-3 text-center">
          <div class="col-4"><strong>01</strong><span>TRAIN WITH PURPOSE</span></div>
          <div class="col-4"><strong>02</strong><span>STAY CONSISTENT</span></div>
          <div class="col-4"><strong>03</strong><span>GET STRONGER</span></div>
        </div>
      </div>
    </section>

    <section id="about" class="section-pad">
      <div class="container">
        <div class="row align-items-end g-4 mb-5">
          <div class="col-lg-7">
            <p class="eyebrow">THE TITANIUM MINDSET</p>
            <h2 class="section-title">MORE THAN A WORKOUT.<br><span>A WAY FORWARD.</span></h2>
          </div>
          <div class="col-lg-5"><p class="muted-copy mb-0">A focused training environment for people ready to put in the work. Find your rhythm, follow your plan, and make every session count.</p></div>
        </div>
        <div class="row g-3">
          <div class="col-6 col-xl-3" *ngFor="let image of galleryImages">
            <img class="feature-gallery-image" [src]="image.src" [alt]="image.alt" loading="lazy">
          </div>
        </div>
      </div>
    </section>

    <section class="membership-band section-pad">
      <div class="container d-flex flex-column flex-lg-row align-items-lg-center justify-content-between gap-4">
        <div><p class="eyebrow">YOUR NEXT CHAPTER STARTS HERE</p><h2 class="section-title mb-0">READY TO PUT IN<br><span>THE WORK?</span></h2></div>
        <a routerLink="/membership" class="btn btn-yellow btn-lg">View membership plans <i class="bi bi-arrow-up-right"></i></a>
      </div>
    </section>
  `
})
export class HomeComponent {
  galleryImages = [
    { src: 'assets/IMG_8341.jpeg', alt: 'Titanium Fitness personal training packages' },
    { src: 'assets/IMG_8342.jpeg', alt: 'Titanium Fitness cardio-included memberships' },
    { src: 'assets/IMG_8413.jpeg', alt: 'Titanium Fitness memberships without cardio' },
    { src: 'assets/IMG_8426.jpeg', alt: 'Titanium Fitness day and week passes' }
  ];

  constructor(public data: GymDataService) {}
}
