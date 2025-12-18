import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { Router } from '@angular/router';
import { MatCardModule } from '@angular/material/card';
import { MatButtonModule } from '@angular/material/button';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatSelectModule } from '@angular/material/select';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { MatSnackBar, MatSnackBarModule } from '@angular/material/snack-bar';
import { MatIconModule } from '@angular/material/icon';
import { ApiService } from '../../services/api.service';

@Component({
  selector: 'app-upload',
  standalone: true,
  imports: [
    CommonModule,
    FormsModule,
    MatCardModule,
    MatButtonModule,
    MatFormFieldModule,
    MatSelectModule,
    MatProgressSpinnerModule,
    MatSnackBarModule,
    MatIconModule
  ],
  templateUrl: './upload.component.html',
  styleUrls: ['./upload.component.css']
})
export class UploadComponent {
  selectedFile: File | null = null;
  targetColumn: string = '';
  dateColumn: string = '';
  uploading: boolean = false;
  columns: string[] = [];
  previewData: { [key: string]: string }[] = [];
  fileName: string = '';

  constructor(
    private apiService: ApiService,
    private router: Router,
    private snackBar: MatSnackBar
  ) {}

  onFileSelected(event: any) {
    const file = event.target.files[0];
    if (file) {
      this.selectedFile = file;
      this.fileName = file.name;
      this.parseCSV(file);
    }
  }

parseCSV(file: File) {
  const reader = new FileReader();
  reader.onload = (e: any) => {
    try {
      const arrayBuffer = e.target.result;
      const decoder = new TextDecoder('iso-8859-1'); // Latin-1 encoding
      const text = decoder.decode(arrayBuffer);
      
      const lines = text.split(/\r?\n/).filter((line: string) => line.trim().length > 0);
      
      if (lines.length > 0) {
        this.columns = lines[0].split(',').map((col: string) => col.trim());
        console.log('Columns detected:', this.columns);
      }
      
      this.previewData = lines.slice(1, 11).map((line: string) => {
        const values = line.split(',');
        const row: { [key: string]: string } = {};
        this.columns.forEach((col, i) => {
          row[col] = values[i]?.trim() || '';
        });
        return row;
      });
    } catch (error) {
      console.error('Error parsing CSV:', error);
      this.snackBar.open('Error reading CSV file', 'Close', { duration: 3000 });
    }
  };
  
  reader.onerror = () => {
    this.snackBar.open('Error reading file', 'Close', { duration: 3000 });
  };
  
  // Read as ArrayBuffer to use TextDecoder
  reader.readAsArrayBuffer(file);
}

  onUpload() {
    if (!this.selectedFile || !this.targetColumn || !this.dateColumn) {
      this.snackBar.open('Please select file and specify columns', 'Close', {
        duration: 3000
      });
      return;
    }

    this.uploading = true;

    this.apiService.uploadDataset(
      this.selectedFile,
      this.targetColumn,
      this.dateColumn
    ).subscribe({
      next: (response) => {
        console.log('Upload response:', response);
        this.snackBar.open('Upload successful!', 'Close', {
          duration: 3000
        });
        // Navigate to training page with dataset ID
        this.router.navigate(['/train', response.datasetId]);
      },
      error: (error) => {
        console.error('Upload error:', error);
        const message = error.error?.message || error.message || 'Upload failed';
        this.snackBar.open('Upload failed: ' + message, 'Close', {
          duration: 5000
        });
        this.uploading = false;
      }
    });
  }
}