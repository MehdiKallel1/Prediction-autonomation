import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { ActivatedRoute, Router } from '@angular/router';
import { MatCardModule } from '@angular/material/card';
import { MatButtonModule } from '@angular/material/button';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatSelectModule } from '@angular/material/select';
import { MatInputModule } from '@angular/material/input';
import { MatSlideToggleModule } from '@angular/material/slide-toggle';
import { MatRadioModule } from '@angular/material/radio';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { MatSnackBar, MatSnackBarModule } from '@angular/material/snack-bar';
import { MatIconModule } from '@angular/material/icon';
import { MatTooltipModule } from '@angular/material/tooltip';
import { ApiService, Dataset } from '../../services/api.service';

@Component({
  selector: 'app-training',
  standalone: true,
  imports: [
    CommonModule,
    FormsModule,
    MatCardModule,
    MatButtonModule,
    MatFormFieldModule,
    MatSelectModule,
    MatInputModule,
    MatSlideToggleModule,
    MatRadioModule,
    MatProgressSpinnerModule,
    MatSnackBarModule,
    MatIconModule,
    MatTooltipModule
  ],
  templateUrl: './training.component.html',
  styleUrls: ['./training.component.css']
})
export class TrainingComponent implements OnInit {
  datasetId: number = 0;
  dataset: Dataset | null = null;
  loading: boolean = false;
  submitting: boolean = false;

  // Training configuration
  selectedModel: 'lstm' | 'tcn' | 'tsmixer' = 'lstm';
  forecastHorizon: number = 12;
  validationSteps: number = 8;
  optimizeHyperparameters: boolean = false;
  optimizationMode: string = 'complete';  // 'fast' or 'complete'
  nTrials: number = 50;
  epochs: number = 40;
  batchSize: number = 32;
  learningRate: number = 0.001;

  models = [
    { 
      value: 'lstm', 
      name: 'LSTM', 
      description: 'Long Short-Term Memory - Good all-around performance',
      speed: 'Fast (2-3s)',
      accuracy: 'Good'
    },
    { 
      value: 'tcn', 
      name: 'TCN', 
      description: 'Temporal Convolutional Network - Fastest training',
      speed: 'Very Fast (1-2s)',
      accuracy: 'Good'
    },
    { 
      value: 'tsmixer', 
      name: 'TSMixer', 
      description: 'Time Series Mixer - Best accuracy, slower',
      speed: 'Slower (3-4s)',
      accuracy: 'Excellent'
    }
  ];

  constructor(
    private route: ActivatedRoute,
    private router: Router,
    private apiService: ApiService,
    private snackBar: MatSnackBar
  ) {}

  ngOnInit() {
    this.route.params.subscribe(params => {
      this.datasetId = +params['id'];
      this.loadDataset();
    });
  }

  loadDataset() {
    this.loading = true;
    this.apiService.getDatasets().subscribe({
      next: (datasets) => {
        this.dataset = datasets.find(d => d.id === this.datasetId) || null;
        if (!this.dataset) {
          this.snackBar.open('Dataset not found', 'Close', { duration: 3000 });
          this.router.navigate(['/upload']);
        }
        this.loading = false;
      },
      error: (error) => {
        console.error('Error loading dataset:', error);
        this.snackBar.open('Error loading dataset', 'Close', { duration: 3000 });
        this.loading = false;
      }
    });
  }

  getSelectedModel() {
    return this.models.find(m => m.value === this.selectedModel);
  }

  getEstimatedTime(): string {
    if (!this.optimizeHyperparameters) {
      // Without optimization
      if (this.selectedModel === 'lstm') return '2-3 seconds';
      if (this.selectedModel === 'tcn') return '1-2 seconds';
      if (this.selectedModel === 'tsmixer') return '3-4 seconds';
      return '2-3 seconds';
    }

    // With optimization
    if (this.optimizationMode === 'fast') {
      // Fast mode - adjust time based on number of trials
      const trials = this.nTrials || 50;
      
      // Base times per 50 trials (in minutes)
      const baseTime = {
        'lstm': 3,
        'tcn': 4,
        'tsmixer': 3.5
      };
      
      const modelTime = baseTime[this.selectedModel] || 3;
      const minutes = Math.round((trials / 50) * modelTime * 2);
      
      // Add warning for very high trial counts
      if (trials > 400) {
        return `~${minutes}-${minutes + 10} minutes ⚠️ (Consider Complete mode)`;
      }
      
      return `~${minutes}-${minutes + 5} minutes`;
    } else {
      // Complete mode (grid search)
      if (this.selectedModel === 'lstm') return '30-45 minutes (648 combinations)';
      if (this.selectedModel === 'tcn') return '60-90 minutes (1,458 combinations)';
      if (this.selectedModel === 'tsmixer') return '45-75 minutes (972 combinations)';
      return '30-90 minutes';
    }
  }

  onSubmit() {
    if (!this.dataset) return;

    this.submitting = true;

    const trainingRequest = {
      datasetId: this.dataset.id,
      modelType: this.selectedModel,
      forecastHorizon: this.forecastHorizon,
      valSteps: this.validationSteps,  // CHANGED
      optimizeHyperparameters: this.optimizeHyperparameters,
      optimizationMode: this.optimizationMode,
      nTrials: this.optimizationMode === 'fast' ? this.nTrials : undefined,
      nEpochs: this.epochs,  // CHANGED
      batchSize: this.batchSize,
      learningRate: this.learningRate,
      targetColumn: this.dataset.targetColumn,
      dateColumn: this.dataset.dateColumn
    };

    console.log('Submitting training request:', trainingRequest);

    this.apiService.createJob(trainingRequest).subscribe({
      next: (response) => {
        console.log('Job created:', response);
        this.snackBar.open('Training job started!', 'Close', { duration: 3000 });
        this.router.navigate(['/monitor', response.jobId]);
      },
      error: (error) => {
        console.error('Error creating job:', error);
        this.snackBar.open('Failed to start training: ' + (error.error?.message || error.message), 'Close', {
          duration: 5000
        });
        this.submitting = false;
      }
    });
  }

  goBack() {
    this.router.navigate(['/upload']);
  }
}