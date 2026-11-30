import { Component, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { RouterLink } from '@angular/router';
import { UrlService } from '../../services/url.service';
import { ShortenResponse } from '../../models/url.model';

const HISTORY_KEY = 'url_shortener_history';

@Component({
  selector: 'app-home',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterLink],
  templateUrl: './home.html',
  styleUrl: './home.scss',
})
export class HomeComponent {
  longUrl = '';
  customCode = '';

  loading = signal(false);
  error = signal<string | null>(null);
  result = signal<ShortenResponse | null>(null);
  copied = signal(false);
  history = signal<ShortenResponse[]>(this.loadHistory());

  constructor(private urlService: UrlService) {}

  onSubmit(): void {
    const trimmedUrl = this.longUrl.trim();
    const trimmedCode = this.customCode.trim();

    this.error.set(null);
    this.copied.set(false);

    if (!trimmedUrl) {
      this.error.set('Please enter a URL to shorten.');
      return;
    }

    if (!/^https?:\/\//i.test(trimmedUrl)) {
      this.error.set('URL must start with http:// or https://');
      return;
    }

    if (trimmedCode && !/^[a-zA-Z0-9]{3,20}$/.test(trimmedCode)) {
      this.error.set('Custom code must be 3–20 alphanumeric characters.');
      return;
    }

    this.loading.set(true);

    this.urlService
      .shortenUrl({
        url: trimmedUrl,
        ...(trimmedCode ? { custom_code: trimmedCode } : {}),
      })
      .subscribe({
        next: (res) => {
          this.result.set(res);
          this.saveToHistory(res);
          this.loading.set(false);
        },
        error: (err) => {
          this.error.set(this.extractErrorMessage(err));
          this.loading.set(false);
        },
      });
  }

  async copyToClipboard(text: string): Promise<void> {
    try {
      await navigator.clipboard.writeText(text);
      this.copied.set(true);
      setTimeout(() => this.copied.set(false), 2000);
    } catch {
      this.error.set('Could not copy to clipboard. Please copy manually.');
    }
  }

  clearHistory(): void {
    localStorage.removeItem(HISTORY_KEY);
    this.history.set([]);
  }

  private extractErrorMessage(err: any): string {
    const detail = err?.error?.detail;
    if (typeof detail === 'string') {
      return detail;
    }
    if (Array.isArray(detail) && detail.length > 0) {
      return detail[0]?.msg || 'Invalid input.';
    }
    if (err?.status === 0) {
      return 'Cannot reach the API server. Make sure the backend is running.';
    }
    return 'Something went wrong while shortening the URL.';
  }

  private loadHistory(): ShortenResponse[] {
    try {
      const raw = localStorage.getItem(HISTORY_KEY);
      return raw ? JSON.parse(raw) : [];
    } catch {
      return [];
    }
  }

  private saveToHistory(item: ShortenResponse): void {
    const current = this.history().filter(
      (entry) => entry.short_code !== item.short_code
    );
    const updated = [item, ...current].slice(0, 5);
    this.history.set(updated);
    try {
      localStorage.setItem(HISTORY_KEY, JSON.stringify(updated));
    } catch {
      // Ignore storage quota errors
    }
  }
}
