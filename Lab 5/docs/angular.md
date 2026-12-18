# Angular

## Components
A component is a TypeScript class marked with the @Component decorator. It has a selector, a template and optional styles. In recent Angular versions components can be standalone, which means they list their own imports instead of belonging to a module.

## Data binding
Interpolation uses double curly braces, like {{ name }}. Property binding uses square brackets, like [disabled]="isBusy". Event binding uses parentheses, like (click)="save()". Two-way binding combines both, written [(ngModel)]="name", and needs FormsModule.

## Services and dependency injection
A service holds shared logic or data. Mark it with @Injectable({ providedIn: 'root' }) so Angular creates one shared instance, then inject it through the component constructor.

## HttpClient and Observables
HttpClient methods such as get() and post() return Observables. You must subscribe to them, or use the async pipe in the template. Unsubscribe from long-lived subscriptions when the component is destroyed to avoid memory leaks.

## Routing
Routes map URL paths to components in a routes array. Use routerLink in templates to navigate and <router-outlet> to show the matched component.
