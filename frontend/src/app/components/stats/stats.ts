import { Component, OnInit, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { ActivatedRoute } from '@angular/router';
import { UrlService } from '../../services/url.service';
import { StatsResponse } from '../../models/url.model';
import { environment } from '../../../environments/environment';

@Component({
  selector: 'app-stats',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './stats.html',
  styleUrl: './stats.scss',
})
export class StatsComponent implements OnInit {
  shortCode = '';
  loading = signal(false);
  error = signal<string | null>(null);
  stats = signal<StatsResponse | null>(null);

  constructor(
    private urlService: UrlService,
    private route: ActivatedRoute
  ) {}

  ngOnInit(): void {
    this.route.queryParams.subscribe((params) => {
      const code = params['code'];
      if (code) {
        this.shortCode = code;
        this.lookup();
      }
    });
  }

  lookup(): void {
    const code = this.shortCode.trim();
    this.error.set(null);

    if (!code) {
      this.error.set('Please enter a short code.');
      return;
    }

    this.loading.set(true);
    this.urlService.getStats(code).subscribe({
      next: (res) => {
        this.stats.set(res);
        this.loading.set(false);
      },
      error: (err) => {
        this.stats.set(null);
        if (err?.status === 404) {
          this.error.set(`Short code '${code}' was not found.`);
        } else if (err?.status === 0) {
          this.error.set('Cannot reach the API server.');
        } else {
          this.error.set(err?.error?.detail || 'Failed to load statistics.');
        }
        this.loading.set(false);
      },
    });
  }

  getShortUrl(code: string): string {
    return `${environment.apiUrl}/${code}`;
  }
}
