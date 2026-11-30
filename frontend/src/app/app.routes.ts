import { Routes } from '@angular/router';
import { HomeComponent } from './components/home/home';
import { StatsComponent } from './components/stats/stats';

export const routes: Routes = [
  { path: '', component: HomeComponent },
  { path: 'stats', component: StatsComponent },
  { path: '**', redirectTo: '' },
];
