# ASP.NET Core

## Dependency injection
ASP.NET Core has a built-in dependency injection container. Services are registered in Program.cs, for example builder.Services.AddScoped<IStudentService, StudentService>(). There are three lifetimes. Transient creates a new instance every time it is requested. Scoped creates one instance per HTTP request. Singleton creates one instance for the whole application lifetime. Use Scoped for services that use DbContext, and avoid injecting a Scoped service into a Singleton.

## Middleware pipeline
Middleware components form a pipeline that handles each request in the order they are added in Program.cs. The order matters. For example, app.UseAuthentication() must come before app.UseAuthorization(), and exception handling should be added first.

## Controllers and routing
Mark API controllers with the [ApiController] attribute and use attribute routing, for example [HttpGet("api/students/{id}")]. The controller should stay thin and call services for the business logic.

## Entity Framework Core
EF Core maps C# classes to database tables. A DbContext holds DbSet properties for each table. To create a migration run: dotnet ef migrations add MigrationName. To apply it to the database run: dotnet ef database update. Queries are written with LINQ.

## Model validation
Use data annotations such as [Required], [StringLength(50)] and [Range(0,100)] on model properties. With [ApiController], invalid models automatically return a 400 Bad Request.
