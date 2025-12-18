import { Component, OnInit, AfterViewInit, ElementRef, ViewChild } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ActivatedRoute, Router } from '@angular/router';
import { MatCardModule } from '@angular/material/card';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatTabsModule } from '@angular/material/tabs';
import { MatTableModule } from '@angular/material/table';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { ApiService, ForecastJob } from '../../services/api.service';
import { Chart, registerables } from 'chart.js';

Chart.register(...registerables);

@Component({
  selector: 'app-results',
  standalone: true,
  imports: [
    CommonModule,
    MatCardModule,
    MatButtonModule,
    MatIconModule,
    MatTabsModule,
    MatTableModule,
    MatProgressSpinnerModule
  ],
  templateUrl: './results.component.html',
  styleUrls: ['./results.component.css']
})
export class ResultsComponent implements OnInit, AfterViewInit {
  @ViewChild('forecastChart') forecastChartRef!: ElementRef<HTMLCanvasElement>;
  @ViewChild('validationChart') validationChartRef!: ElementRef<HTMLCanvasElement>;

  jobId: number = 0;
  job: ForecastJob | null = null;
  loading: boolean = true;

  futurePredictions: number[] = [];
  validationData: any[] = [];
  hyperparameters: any = null;

  forecastChart?: Chart;
  validationChart?: Chart;

  constructor(
    private route: ActivatedRoute,
    private router: Router,
    private apiService: ApiService
  ) {}

  ngOnInit() {
    this.route.params.subscribe(params => {
      this.jobId = +params['id'];
      this.loadResults();
    });
  }

  ngAfterViewInit() {
    // Charts will be created after data loads
  }

  loadResults() {
    this.loading = true;
    this.apiService.getJobStatus(this.jobId).subscribe({
      next: (job) => {
        this.job = job;
        
        if (job.result) {
          // Parse future predictions
          try {
            this.futurePredictions = JSON.parse(job.result.futurePredictions);
          } catch (e) {
            console.error('Error parsing predictions:', e);
          }

          // Parse validation results
          try {
            this.validationData = JSON.parse(job.result.validationResults);
          } catch (e) {
            console.error('Error parsing validation:', e);
          }

          // Parse hyperparameters
          try {
            this.hyperparameters = JSON.parse(job.result.bestHyperparameters);
          } catch (e) {
            console.error('Error parsing hyperparameters:', e);
          }

          // Create charts after data is loaded
          setTimeout(() => this.createCharts(), 100);
        }

        this.loading = false;
      },
      error: (error) => {
        console.error('Error loading results:', error);
        this.loading = false;
      }
    });
  }

  createCharts() {
    this.createForecastChart();
    this.createValidationChart();
  }

  createForecastChart() {
    if (!this.forecastChartRef) return;

    const ctx = this.forecastChartRef.nativeElement.getContext('2d');
    if (!ctx) return;

    // Destroy existing chart
    if (this.forecastChart) {
      this.forecastChart.destroy();
    }

    const labels = this.futurePredictions.map((_, i) => `Period ${i + 1}`);

    this.forecastChart = new Chart(ctx, {
      type: 'line',
      data: {
        labels: labels,
        datasets: [{
          label: 'Forecast',
          data: this.futurePredictions,
          borderColor: '#00bcd4',
          backgroundColor: 'rgba(0, 188, 212, 0.1)',
          borderWidth: 3,
          fill: true,
          tension: 0.4,
          pointRadius: 5,
          pointHoverRadius: 7,
          pointBackgroundColor: '#00bcd4',
          pointBorderColor: '#fff',
          pointBorderWidth: 2
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: {
            display: true,
            position: 'top'
          },
          title: {
            display: true,
            text: 'Future Predictions',
            font: { size: 16, weight: 'bold' }
          },
          tooltip: {
            mode: 'index',
            intersect: false
          }
        },
        scales: {
          y: {
            beginAtZero: false,
            grid: { color: '#e0e0e0' },
            ticks: { font: { size: 12 } }
          },
          x: {
            grid: { color: '#f5f5f5' },
            ticks: { font: { size: 12 } }
          }
        }
      }
    });
  }

  createValidationChart() {
    if (!this.validationChartRef || !this.validationData.length) return;

    const ctx = this.validationChartRef.nativeElement.getContext('2d');
    if (!ctx) return;

    // Destroy existing chart
    if (this.validationChart) {
      this.validationChart.destroy();
    }

    const labels = this.validationData.map(d => d.date || '');
    const predictions = this.validationData.map(d => d.preds);
    const actuals = this.validationData.map(d => d.actual);

    this.validationChart = new Chart(ctx, {
      type: 'line',
      data: {
        labels: labels,
        datasets: [
          {
            label: 'Actual',
            data: actuals,
            borderColor: '#4caf50',
            backgroundColor: 'rgba(76, 175, 80, 0.1)',
            borderWidth: 3,
            fill: false,
            tension: 0.4,
            pointRadius: 5,
            pointHoverRadius: 7
          },
          {
            label: 'Predicted',
            data: predictions,
            borderColor: '#ff9800',
            backgroundColor: 'rgba(255, 152, 0, 0.1)',
            borderWidth: 3,
            fill: false,
            tension: 0.4,
            pointRadius: 5,
            pointHoverRadius: 7,
            borderDash: [5, 5]
          }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: {
            display: true,
            position: 'top'
          },
          title: {
            display: true,
            text: 'Validation: Actual vs Predicted',
            font: { size: 16, weight: 'bold' }
          },
          tooltip: {
            mode: 'index',
            intersect: false
          }
        },
        scales: {
          y: {
            beginAtZero: false,
            grid: { color: '#e0e0e0' },
            ticks: { font: { size: 12 } }
          },
          x: {
            grid: { color: '#f5f5f5' },
            ticks: { 
              font: { size: 11 },
              maxRotation: 45,
              minRotation: 45
            }
          }
        }
      }
    });
  }

  getHyperparameterKeys(): string[] {
    return this.hyperparameters ? Object.keys(this.hyperparameters) : [];
  }

  downloadResults() {
    const data = {
      jobId: this.job?.jobId,
      model: this.job?.modelType,
      metrics: {
        rmse: this.job?.result?.rmse,
        mape: this.job?.result?.mape
      },
      predictions: this.futurePredictions,
      validation: this.validationData,
      hyperparameters: this.hyperparameters
    };

    const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `forecast-results-${this.jobId}.json`;
    a.click();
    window.URL.revokeObjectURL(url);
  }

  goBack() {
    this.router.navigate(['/monitor', this.jobId]);
  }

  startNewJob() {
    this.router.navigate(['/upload']);
  }
}