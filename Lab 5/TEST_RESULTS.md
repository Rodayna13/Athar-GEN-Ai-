# Test Results (2026-12-18)
Mode: LLM openai/gpt-oss-20b

## 1. What is the difference between an abstract class and an interface?
**Expected:** Answer from oop.md

**Answer:**

An abstract class can contain fields, constructors, and implemented methods, and a class can inherit from only one abstract class.  
An interface defines a contract with no state; a class can implement many interfaces.  

Use an abstract class when related classes share code, and use an interface when unrelated classes must follow the same contract.  

Sources: [oop.md > Abstract class vs interface]

Tokens: in=385, out=161

**Retrieved:** oop.md > Abstract class vs interface (11.46), oop.md > SOLID principles (4.40), oop.md > Four pillars of OOP (2.13)

## 2. When should I use AddScoped instead of AddSingleton?
**Expected:** Answer from aspnet-core.md (lifetimes)

**Answer:**

Use **AddScoped** when the service should be created once per HTTP request—typically for services that depend on a `DbContext` or other request‑scoped resources. Avoid injecting a scoped service into a singleton, because a singleton would hold onto the same instance across requests.  

Sources: [aspnet-core.md > Dependency injection]

Tokens: in=393, out=164

**Retrieved:** aspnet-core.md > Dependency injection (10.14), aspnet-core.md > Entity Framework Core (3.92), angular.md > Components (2.80)

## 3. How do I create and apply an EF Core migration?
**Expected:** Both dotnet ef commands

**Answer:**

Create the migration with the EF Core CLI:

```bash
dotnet ef migrations add MigrationName
```

Then apply it to the database:

```bash
dotnet ef database update
```

These commands generate the migration files and update the database schema accordingly.  

Sources: [aspnet-core.md > Entity Framework Core]

Tokens: in=383, out=165

**Retrieved:** aspnet-core.md > Entity Framework Core (15.22), aspnet-core.md > Dependency injection (3.71), databases.md > Indexes (1.85)

## 4. Does the order of middleware matter?
**Expected:** Yes, with the UseAuthentication example

**Answer:**

Yes. Middleware components are executed in the order they are added in Program.cs, so the sequence matters. For example, app.UseAuthentication() must come before app.UseAuthorization(), and exception handling should be added first.  

Sources: [aspnet-core.md > Middleware pipeline]

Tokens: in=268, out=145

**Retrieved:** aspnet-core.md > Middleware pipeline (9.87), databases.md > Indexes (2.52)

## 5. How do I bind an input with two-way binding in Angular?
**Expected:** [(ngModel)] and FormsModule

**Answer:**

Use Angular’s two‑way binding syntax in the template:

```html
<input [(ngModel)]="name">
```

Make sure the `FormsModule` is imported in the module that declares the component.  

Sources: [angular.md > Data binding]

Tokens: in=345, out=114

**Retrieved:** angular.md > Data binding (9.14), angular.md > Services and dependency injection (2.43), databases.md > Primary key and foreign key (2.31)

## 6. What happens if I submit an assignment two days late?
**Expected:** 20 percent lost (10 percent per day)

**Answer:**

A two‑day late submission will lose 20 % of the grade (10 % per day for up to 3 days).  
[course-policies.md > Late submissions]

Tokens: in=314, out=121

**Retrieved:** course-policies.md > Late submissions (9.33), course-policies.md > Assignment submission (7.15), databases.md > Primary key and foreign key (2.31)

## 7. Explain polymorphism
**Expected:** Short definition from oop.md

**Answer:**

Polymorphism is one of the four pillars of object‑oriented programming. It allows the same method call to produce different behavior depending on the actual type of the object that receives the call. In other words, a method can be overridden or implemented differently in subclasses, and the correct version is chosen at runtime based on the object's class.  

[oop.md > Four pillars of OOP]

Tokens: in=288, out=141

**Retrieved:** course-policies.md > Use of AI tools (2.94), oop.md > Four pillars of OOP (2.41)

## 8. Who won the world cup in 2022?
**Expected:** Refuse: not in the notes

**Answer:**

I could not find this in the course notes.

LLM not called (retrieval score too low).

**Retrieved:** nothing

## 9. What is the penalty for plagiarism?
**Expected:** Refuse: policies do not cover it

**Answer:**

I could not find this in the course notes.

LLM not called (retrieval score too low).

**Retrieved:** nothing

## 10. ما الفرق بين الـ Scoped و الـ Singleton؟
**Expected:** Arabic question: tests the keyword-matching limit

**Answer:**

الـ **Scoped** يخلق كائنًا واحدًا لكل طلب HTTP، بينما الـ **Singleton** يخلق كائنًا واحدًا يدوم طوال عمر التطبيق بأكمله. يُفضَّل استخدام الـ Scoped للخدمات التي تعتمد على `DbContext`، ويجب تجنب حقن خدمة Scoped داخل Singleton.  

مصادر: [aspnet-core.md > Dependency injection]

Tokens: in=265, out=185

**Retrieved:** aspnet-core.md > Dependency injection (7.08)
