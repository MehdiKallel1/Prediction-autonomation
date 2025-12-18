import { Routes } from '@angular/router';
import { MainLayoutComponent } from './layout/main-layout/main-layout.component';
import { DashboardComponent } from './components/dashboard/dashboard.component';
import { UploadComponent } from './components/upload/upload.component';
import { TrainingComponent } from './components/training/training.component';
import { MonitorComponent } from './components/monitor/monitor.component';
import { ResultsComponent } from './components/results/results.component';

export const routes: Routes = [
  {
    path: '',
    component: MainLayoutComponent,
    children: [
      { path: '', redirectTo: '/dashboard', pathMatch: 'full' },
      { path: 'dashboard', component: DashboardComponent },
      { path: 'upload', component: UploadComponent },
      { path: 'train/:id', component: TrainingComponent },
      { path: 'monitor/:id', component: MonitorComponent },
      { path: 'results/:id', component: ResultsComponent },
    ]
  }
];