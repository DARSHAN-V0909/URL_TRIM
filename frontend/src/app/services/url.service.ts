import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../environments/environment';
import {
  ShortenRequest,
  ShortenResponse,
  StatsResponse,
} from '../models/url.model';

@Injectable({
  providedIn: 'root',
})
export class UrlService {
  private readonly apiUrl = environment.apiUrl;

  constructor(private http: HttpClient) {}

  shortenUrl(payload: ShortenRequest): Observable<ShortenResponse> {
    return this.http.post<ShortenResponse>(`${this.apiUrl}/shorten`, payload);
  }

  getStats(shortCode: string): Observable<StatsResponse> {
    return this.http.get<StatsResponse>(
      `${this.apiUrl}/stats/${encodeURIComponent(shortCode.trim())}`
    );
  }
}
