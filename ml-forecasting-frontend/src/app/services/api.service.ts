import { Injectable } from '@angular/core';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { Observable } from 'rxjs';

export interface Dataset {
  id: number;
  fileId: string;
  originalFilename: string;
  rowCount: number;
  targetColumn: string;
  dateColumn: string;
  frequency: string;
  dateRangeStart: string;
  dateRangeEnd: string;
  uploadedAt: string;
}

export interface TrainingRequest {
  datasetId: number;
  modelType: 'lstm' | 'tcn' | 'tsmixer';
  targetColumn: string;
  dateColumn: string;
  forecastHorizon: number;
  valSteps: number;
  optimizeHyperparameters: boolean;
  nTrials?: number;
  nEpochs: number;
  batchSize: number;
  learningRate: number;
}

export interface ForecastJob {
  jobId: number;
  jobUuid: string;
  datasetId: number;
  datasetFilename: string;
  modelType: string;
  status: 'PENDING' | 'QUEUED' | 'RUNNING' | 'COMPLETED' | 'FAILED';
  progress: number;
  statusMessage: string;
  createdAt: string;
  startedAt?: string;
  completedAt?: string;
  executionTimeSeconds?: number;
  errorMessage?: string;
  result?: ForecastResult;
}

export interface ForecastResult {
  rmse: number;
  mape: number;
  futurePredictions: string;
  validationResults: string;
  bestHyperparameters: string;
}

@Injectable({
  providedIn: 'root'
})
export class ApiService {
  private apiUrl = 'http://localhost:8080';

  constructor(private http: HttpClient) {}

  uploadDataset(file: File, targetColumn: string, dateColumn: string): Observable<any> {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('targetColumn', targetColumn);
    formData.append('dateColumn', dateColumn);

    return this.http.post(`${this.apiUrl}/api/datasets/upload`, formData);
  }

  getDatasets(): Observable<Dataset[]> {
    return this.http.get<Dataset[]>(`${this.apiUrl}/api/datasets`);
  }

  createJob(request: TrainingRequest): Observable<ForecastJob> {
    return this.http.post<ForecastJob>(`${this.apiUrl}/api/forecast-jobs`, request);
  }

  getJobStatus(jobId: number): Observable<ForecastJob> {
    return this.http.get<ForecastJob>(`${this.apiUrl}/api/forecast-jobs/${jobId}/status`);
  }

  getAllJobs(): Observable<ForecastJob[]> {
    return this.http.get<ForecastJob[]>(`${this.apiUrl}/api/forecast-jobs`);
  }
  
}