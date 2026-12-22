import { inject , Component, signal } from '@angular/core';
import { HttpClient, HttpErrorResponse } from '@angular/common/http';
import { FormsModule } from '@angular/forms';
import { switchMap } from 'rxjs';

@Component({
  imports: [FormsModule],
  selector: 'app-root',
  styleUrl: './app.css',
  templateUrl: './app.html',
})

export class App {
  doctorId: number | null = null;
  password = '';
  message = signal('');
  loading = signal(false);

  private http = inject(HttpClient);
  private api = 'http://127.0.0.1:8000';

  login(){
    this.loading.set(true); // request started
    this.message.set(''); // Clear Old message before new login request 

    const details = { doctor_id: this.doctorId, password: this.password } // variables can't be reassigned later , details variable , [doctor_id, password] is backend expecting

    this.http.post<{ access_token: string }>(`${this.api}/token`, details).pipe(
      switchMap(({ access_token }) =>
        this.http.get<{ schedule: string | null }>(`${this.api}/doctor/schedule`, {
          headers: { Authorization: `Bearer ${access_token}` }
        })
      )
    ).subscribe({
      next: ({ schedule }) => {
        this.message.set(schedule ? `Your schedule: ${schedule}` : 'No Schedule set.');
        this.password = '';
        this.loading.set(false);
      },
      error: (error: HttpErrorResponse) => {
        this.message.set(error.error?.detail ?? 'Could not reach the api');
        this.loading.set(false);
      }
    }
    )
  }
}