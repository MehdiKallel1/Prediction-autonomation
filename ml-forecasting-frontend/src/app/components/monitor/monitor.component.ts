import { Component, OnInit, OnDestroy } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ActivatedRoute, Router } from '@angular/router';
import { MatCardModule } from '@angular/material/card';
import { MatButtonModule } from '@angular/material/button';
import { MatProgressBarModule } from '@angular/material/progress-bar';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { MatIconModule } from '@angular/material/icon';
import { MatChipsModule } from '@angular/material/chips';
import { ApiService, ForecastJob } from '../../services/api.service';
import { interval, Subscription } from 'rxjs';
import { switchMap } from 'rxjs/operators';
import { MatDialog } from '@angular/material/dialog'; 

@Component({
  selector: 'app-monitor',
  standalone: true,
  imports: [
    CommonModule,
    MatCardModule,
    MatButtonModule,
    MatProgressBarModule,
    MatProgressSpinnerModule,
    MatIconModule,
    MatChipsModule
  ],
  templateUrl: './monitor.component.html',
  styleUrls: ['./monitor.component.css']
})
export class MonitorComponent implements OnInit, OnDestroy {
  jobId: number = 0;
  job: ForecastJob | null = null;
  loading: boolean = true;
  pollingSubscription?: Subscription;

  constructor(
    private route: ActivatedRoute,
    private router: Router,
    private apiService: ApiService
  ) {}

  ngOnInit() {
    this.route.params.subscribe(params => {
      this.jobId = +params['id'];
      this.startPolling();
    });
  }

  ngOnDestroy() {
    this.stopPolling();
  }

  startPolling() {
    // Poll immediately, then every 3 seconds
    this.loadJobStatus();
    
    this.pollingSubscription = interval(3000)
      .pipe(
        switchMap(() => this.apiService.getJobStatus(this.jobId))
      )
      .subscribe({
        next: (job) => {
          this.job = job;
          this.loading = false;
          console.log('Job status:', job.status, 'Progress:', job.progress);

          // Stop polling if job is complete or failed
          if (job.status === 'COMPLETED' || job.status === 'FAILED') {
            this.stopPolling();
          }
        },
        error: (error) => {
          console.error('Error loading job:', error);
          this.loading = false;
        }
      });
  }

  stopPolling() {
    if (this.pollingSubscription) {
      this.pollingSubscription.unsubscribe();
    }
  }

  loadJobStatus() {
    this.apiService.getJobStatus(this.jobId).subscribe({
      next: (job) => {
        this.job = job;
        this.loading = false;
      },
      error: (error) => {
        console.error('Error loading job:', error);
        this.loading = false;
      }
    });
  }

  getStatusIcon(): string {
    if (!this.job) return 'help';
    switch (this.job.status) {
      case 'PENDING': return 'schedule';
      case 'QUEUED': return 'hourglass_empty';
      case 'RUNNING': return 'sync';
      case 'COMPLETED': return 'check_circle';
      case 'FAILED': return 'error';
      default: return 'help';
    }
  }

  getStatusClass(): string {
    if (!this.job) return '';
    switch (this.job.status) {
      case 'PENDING': return 'status-pending';
      case 'QUEUED': return 'status-queued';
      case 'RUNNING': return 'status-running';
      case 'COMPLETED': return 'status-completed';
      case 'FAILED': return 'status-failed';
      default: return '';
    }
  }

  viewResults() {
    this.router.navigate(['/results', this.jobId]);
  }

  startNewJob() {
    this.router.navigate(['/upload']);
  }

  retryJob() {
    if (this.job) {
      this.router.navigate(['/train', this.job.jobId]);
    }
  }

  formatDuration(seconds?: number): string {
    if (!seconds) return 'N/A';
    if (seconds < 60) return `${seconds}s`;
    const minutes = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${minutes}m ${secs}s`;
  }
  
}