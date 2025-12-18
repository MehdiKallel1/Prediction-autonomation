import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Router } from '@angular/router';
import { MatCardModule } from '@angular/material/card';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatTableModule } from '@angular/material/table';
import { MatChipsModule } from '@angular/material/chips';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { ApiService, ForecastJob, Dataset } from '../../services/api.service';

@Component({
  selector: 'app-dashboard',
  standalone: true,
  imports: [
    CommonModule,
    MatCardModule,
    MatButtonModule,
    MatIconModule,
    MatTableModule,
    MatChipsModule,
    MatProgressSpinnerModule
  ],
  templateUrl: './dashboard.component.html',
  styleUrls: ['./dashboard.component.css']
})
export class DashboardComponent implements OnInit {
  jobs: ForecastJob[] = [];
  datasets: Dataset[] = [];
  loading: boolean = true;

  displayedColumns: string[] = ['id', 'filename', 'model', 'status', 'created', 'progress', 'mape', 'actions'];

  constructor(
    private apiService: ApiService,
    private router: Router
  ) {}

  ngOnInit() {
    this.loadData();
  }

  loadData() {
    this.loading = true;

    // Load datasets and jobs list
    Promise.all([
      this.apiService.getAllJobs().toPromise(),
      this.apiService.getDatasets().toPromise()
    ]).then(async ([jobs, datasets]) => {
      this.datasets = datasets || [];
      
      // Load full details for each job (to get results)
      if (jobs && jobs.length > 0) {
        const jobDetailsPromises = jobs.map(job => 
          this.apiService.getJobStatus(job.jobId).toPromise()
        );
        const jobDetails = await Promise.all(jobDetailsPromises);
        this.jobs = jobDetails.filter((job): job is ForecastJob => job !== undefined);
      } else {
        this.jobs = [];
      }
      
      this.loading = false;
    }).catch(error => {
      console.error('Error loading data:', error);
      this.loading = false;
    });
  }

  getStatusClass(status: string): string {
    switch (status) {
      case 'PENDING': return 'status-pending';
      case 'QUEUED': return 'status-queued';
      case 'RUNNING': return 'status-running';
      case 'COMPLETED': return 'status-completed';
      case 'FAILED': return 'status-failed';
      default: return '';
    }
  }

  viewJob(job: ForecastJob) {
    if (job.status === 'COMPLETED') {
      this.router.navigate(['/results', job.jobId]);
    } else {
      this.router.navigate(['/monitor', job.jobId]);
    }
  }

  startNewForecast() {
    this.router.navigate(['/upload']);
  }

  getCompletedJobs(): number {
    return this.jobs.filter(j => j.status === 'COMPLETED').length;
  }

  getRunningJobs(): number {
    return this.jobs.filter(j => j.status === 'RUNNING' || j.status === 'QUEUED').length;
  }

  getAverageMAPE(): number {
    const completedJobs = this.jobs.filter(j => j.status === 'COMPLETED' && j.result?.mape);
    if (completedJobs.length === 0) return 0;
    const sum = completedJobs.reduce((acc, j) => acc + (j.result?.mape || 0), 0);
    return sum / completedJobs.length;
  }
}