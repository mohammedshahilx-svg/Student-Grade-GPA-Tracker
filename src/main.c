#include<stdio.h>
#include<string.h>

struct Student
{
    unsigned int student_roll;
    char name[50];
    float grades[10];
    unsigned char course_count;
    char courses[10][50];
};

// Saves all student records into student_data.txt

void save_students(struct Student students[], int student_count)
{
    FILE *file = fopen("student_data.txt","w");

    if(file == NULL)
    {
        printf("Error saving student records.\n");
        return;
    }

    for(int i = 0; i < student_count; i++)
    {
        fprintf(file,"%u\n",students[i].student_roll);
        fprintf(file,"%s\n",students[i].name);
        fprintf(file,"%hhu\n",students[i].course_count);

        for(int j = 0; j < students[i].course_count; j++)
        {
            fprintf(file,"%s\n",students[i].courses[j]);
            fprintf(file,"%.2f\n",students[i].grades[j]);
        }
    }

    fclose(file);
}

// Enrolls a new student and saves their information

void enroll_student(struct Student students[], int *student_count)
{
    if(*student_count >= 150)
    {
        printf("Student limit reached!\n");
        return;
    }

    unsigned int roll;
    int found = 0;

    printf("\nEnter Student Roll: ");
    scanf("%u",&roll);

    for(int i = 0; i < *student_count; i++)
    {
        if(students[i].student_roll == roll)
        {
            found = 1;
            break;
        }
    }

    if(found == 1)
    {
        printf("Student already exists!\n");
        return;
    }

    students[*student_count].student_roll = roll;

    printf("Enter Student Name: ");
    scanf(" %49[^\n]",students[*student_count].name);

    students[*student_count].course_count = 0;

    (*student_count)++;

    save_students(students,*student_count);

    printf("\nStudent enrolled successfully!\n");
}

// Adds course names and grade points to a student's record

void add_grade(struct Student students[], int student_count)
{
    unsigned int roll;
    int found = 0;

    printf("\nEnter Student Roll: ");
    scanf("%u",&roll);

    for(int i = 0; i < student_count; i++)
    {
        if(students[i].student_roll == roll)
        {
            found = 1;

            if(students[i].course_count >= 10)
            {
                printf("Maximum course limit reached!\n");
                return;
            }

            int choice = 1;

            do
            {
                int index = students[i].course_count;

                printf("\nEnter Course Name: ");
                scanf(" %49[^\n]",students[i].courses[index]);

                do
                {
                    printf("Enter Grade (0.0 - 4.0): ");
                    scanf("%f",&students[i].grades[index]);

                    if(students[i].grades[index] < 0.0 || students[i].grades[index] > 4.0)
                    {
                        printf("Invalid grade! Please enter a grade between 0.0 and 4.0.\n");
                    }

                } while(students[i].grades[index] < 0.0 || students[i].grades[index] > 4.0);

                students[i].course_count++;

                printf("\nCourse added successfully!\n");

                if(students[i].course_count >= 10)
                {
                    printf("Maximum course limit reached!\n");
                    break;
                }

                printf("\n1. Add Another Course\n");
                printf("2. Finish\n");
                printf("Enter your choice: ");
                scanf("%d",&choice);

            } while(choice == 1);

            save_students(students,student_count);

            return;
        }
    }

    if(found == 0)
    {
        printf("Student not found!\n");
    }
}

// Calculates and displays a student's GPA

void compute_gpa(struct Student students[], int student_count)
{
    unsigned int roll;
    int found = 0;

    printf("\nEnter Student Roll: ");
    scanf("%u",&roll);

    for(int i = 0; i < student_count; i++)
    {
        if(students[i].student_roll == roll)
        {
            found = 1;

            if(students[i].course_count == 0)
            {
                printf("\nNo grades available. Add grades first.\n");
                return;
            }

            float total = 0.0;

            for(int j = 0; j < students[i].course_count; j++)
            {
                total = total + students[i].grades[j];
            }

            float gpa = total / students[i].course_count;

            printf("\nStudent Name: %s\n",students[i].name);
            printf("Student Roll: %u\n",students[i].student_roll);
            printf("GPA: %.2f\n",gpa);

            return;
        }
    }

    if(found == 0)
    {
        printf("\nStudent not found!\n");
    }
}

// Displays students ranked by GPA using dense ranking

void class_ranking(struct Student students[], int student_count)
{
    if(student_count == 0)
    {
        printf("\nNo students available!\n");
        return;
    }

    float gpa[150];

    for(int i = 0; i < student_count; i++)
    {
        float total = 0.0;

        for(int j = 0; j < students[i].course_count; j++)
        {
            total = total + students[i].grades[j];
        }

        if(students[i].course_count > 0)
        {
            gpa[i] = (int)((total / students[i].course_count) * 100 + 0.5) / 100.0;
        }
        else
        {
            gpa[i] = 0.0;
        }
    }

    // Sorts students by GPA from highest to lowest

    for(int i = 0; i < student_count - 1; i++)
    {
        for(int j = i + 1; j < student_count; j++)
        {
            if(gpa[i] < gpa[j])
            {
                float temp_gpa = gpa[i];
                gpa[i] = gpa[j];
                gpa[j] = temp_gpa;

                struct Student temp_student = students[i];
                students[i] = students[j];
                students[j] = temp_student;
            }
        }
    }

    printf("\n========== CLASS RANKING ==========\n");
    printf("\nRank\tRoll\tName\t\tGPA\n");

    int rank = 1;

    for(int i = 0; i < student_count; i++)
    {
        if(i > 0 && gpa[i] != gpa[i - 1])
        {
            rank++;
        }

        printf("%d\t%u\t%-15s %.2f\n",
        rank,
        students[i].student_roll,
        students[i].name,
        gpa[i]);
    }
}

// Displays a student's academic transcript

void export_transcript(struct Student students[], int student_count)
{
    unsigned int roll;
    int found = 0;

    printf("\nEnter Student Roll: ");
    scanf("%u",&roll);

    for(int i = 0; i < student_count; i++)
    {
        if(students[i].student_roll == roll)
        {
            found = 1;

            printf("\n========== STUDENT TRANSCRIPT ==========\n");

            printf("\nStudent Name: %s\n",students[i].name);
            printf("Student Roll: %u\n",students[i].student_roll);

            printf("\n%-25s %s\n","Course","Grade");
            printf("----------------------------------------\n");

            float total = 0.0;

            for(int j = 0; j < students[i].course_count; j++)
            {
                printf("%-25s %.2f\n",
                students[i].courses[j],
                students[i].grades[j]);

                total = total + students[i].grades[j];
            }

            if(students[i].course_count > 0)
            {
                float gpa = total / students[i].course_count;

                printf("----------------------------------------\n");
                printf("\nGPA: %.2f / 4.00\n",gpa);
            }
            else
            {
                printf("\nNo grades available.\n");
            }

            printf("\n========================================\n");

            return;
        }
    }

    if(found == 0)
    {
        printf("\nStudent not found!\n");
    }
}

int main()
{
    struct Student students[150];
    int student_count = 0;
    int choice;

    FILE *file;
    file = fopen("student_data.txt","r");

    if(file == NULL)
    {
        printf("No existing student records found.\n");
    }
    else
    {
        while(student_count < 150 && fscanf(file,"%u\n",&students[student_count].student_roll) == 1)
        {
            if(fgets(students[student_count].name,50,file) == NULL)
            {
                printf("Invalid student data found!\n");
                break;
            }

            students[student_count].name[strcspn(students[student_count].name,"\n")] = '\0';

            if(fscanf(file,"%hhu\n",&students[student_count].course_count) != 1 ||
               students[student_count].course_count > 10)
            {
                printf("Invalid student data found!\n");
                break;
            }

            int valid = 1;

            for(int i = 0; i < students[student_count].course_count; i++)
            {
                if(fgets(students[student_count].courses[i],50,file) == NULL)
                {
                    valid = 0;
                    break;
                }

                students[student_count].courses[i][strcspn(students[student_count].courses[i],"\n")] = '\0';

                if(fscanf(file,"%f\n",&students[student_count].grades[i]) != 1 ||
                   students[student_count].grades[i] < 0.0 ||
                   students[student_count].grades[i] > 4.0)
                {
                    valid = 0;
                    break;
                }
            }

            if(valid == 0)
            {
                printf("Invalid student data found!\n");
                break;
            }

            student_count++;
        }

        fclose(file);
    }

    do
    {
        printf("\n===== STUDENT GRADE & GPA TRACKER =====\n");
        printf("1. Enroll Student\n");
        printf("2. Add Grade\n");
        printf("3. Calculate GPA\n");
        printf("4. Class Ranking\n");
        printf("5. Export Transcript\n");
        printf("6. Exit\n");

        printf("\nEnter your choice: ");
        scanf("%d",&choice);

        if(choice == 1)
        {
            enroll_student(students,&student_count);
        }
        else if(choice == 2)
        {
            add_grade(students,student_count);
        }
        else if(choice == 3)
        {
            compute_gpa(students,student_count);
        }
        else if(choice == 4)
        {
            class_ranking(students,student_count);
        }
        else if(choice == 5)
        {
            export_transcript(students,student_count);
        }
        else if(choice == 6)
        {
            printf("Thank you for using the Student Grade & GPA Tracker!\n");
        }
        else
        {
            printf("Invalid choice!\n");
        }

    } while(choice != 6);

    return 0;
}
