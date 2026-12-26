import { Component } from '@angular/core';
import { RouterLink, RouterLinkActive } from '@angular/router';

@Component({
  selector: 'app-navbar',
  standalone: true,
  imports: [RouterLink, RouterLinkActive],
  template: `
    <nav class="navbar navbar-expand-lg navbar-dark site-nav">
      <div class="container">
        <a class="navbar-brand brand" routerLink="/">
          <span class="brand-mark">T</span> TITANIUM <span class="brand-yellow">FITNESS 2.0</span>
        </a>
        <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#mainNav" aria-label="Toggle navigation">
          <span class="navbar-toggler-icon"></span>
        </button>
        <div class="collapse navbar-collapse" id="mainNav">
          <div class="navbar-nav ms-auto align-items-lg-center gap-lg-3">
            <a class="nav-link" routerLink="/" routerLinkActive="active" [routerLinkActiveOptions]="{exact:true}">Home</a>
            <a class="nav-link" routerLink="/membership" routerLinkActive="active">Membership</a>
            <a class="nav-link" href="#contact">Contact</a>
            <a class="btn btn-yellow ms-lg-2" routerLink="/membership">Join the gym <i class="bi bi-arrow-up-right"></i></a>
          </div>
        </div>
      </div>
    </nav>
  `
})
export class NavbarComponent {}
