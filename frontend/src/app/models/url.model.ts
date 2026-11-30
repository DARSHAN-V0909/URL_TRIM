export interface ShortenRequest {
  url: string;
  custom_code?: string;
}

export interface ShortenResponse {
  short_code: string;
  short_url: string;
  original_url: string;
  created_at: string;
}

export interface StatsResponse {
  short_code: string;
  original_url: string;
  visit_count: number;
  created_at: string;
}
