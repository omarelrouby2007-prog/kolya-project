#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct
{

    int month;
    int year;


} date;
typedef struct
{

    char ISBN[20];
    char title[100];
    char Author_name[20];
    int quantity;
    float price;
    date publication ;



} books;

int loadbooks(books arr[])
{


    FILE * f=fopen( "books.txt.txt","r");
    if(f==NULL){
    printf("Error: cannot open books.txt\n");
    return 0;
   }

    char ch[300];
    int i=0;
    while(fgets(ch,300,f)!=NULL)
    {


        char *token;

        token=strtok(ch,",");
        strcpy(arr[i].ISBN,token);
        token=strtok(NULL,",");
        strcpy(arr[i].title,token);
        token=strtok(NULL,",");
        strcpy(arr[i].Author_name,token);
        token=strtok(NULL,",");
        sscanf(token,"%d",&arr[i].quantity);
        token=strtok(NULL,",");
        sscanf(token,"%f",&arr[i].price);
        token=strtok(NULL,",");
        sscanf(token,"%d-%d",&arr[i].publication.month,&arr[i].publication.year);

        i++;
    }

    fclose(f);
    return i;





}
void searchbook(books arr[],int size,char isbn[])
{

    int found=0;
    for(int i=0; i<size; i++)
    {

        if(strcmp(arr[i].ISBN,isbn)==0)
        {

            printf("name of the books:%s\n",arr[i].title);
            printf("ISBN:%s\n",arr[i].ISBN);
            printf("Author name:%s\n",arr[i].Author_name);
            printf("quantity:%d\n",arr[i].quantity);
            printf("price:%f\n",arr[i].price);
            printf("date of publish:%d-%d\n",arr[i].publication.month,arr[i].publication.year);

            found=1;
            break;
        }
        else
        {
            found=0;
        }


    }
    if (found==0)
    {

        printf("book not found\n");
    }




//هو عاوز كمان التاريخ رقم و كلام


}
int addbook(books arr[],int size,char isbn[])
{


    if(strlen(isbn)!=14)
    {

        printf("error isbn must be 14 digits\n");
        return 0;
    }

    for(int i=0; i<size; i++)
    {


        if(strcmp(arr[i].ISBN,isbn)==0)
        {

            printf("book is duplicate\n");
            return 0;
        }

    }
    strcpy(arr[size].ISBN,isbn);
    printf("enter title:\n");
    getchar();
    gets(arr[size].title);
    printf("enter name authour:\n");
    gets(arr[size].Author_name);
    printf("enter quanitiy:\n");
    scanf("%d",&arr[size].quantity);
    printf("enter price:\n");
    scanf("%f",&arr[size].price);
    printf("enter date:\n");
    scanf("%d-%d",&arr[size].publication.month,&arr[size].publication.year);
    if(arr[size].publication.month<1||arr[size].publication.month>12 )
    {

        printf("error:invalid date\n");
        return size;
    }
    size++;
    return size;

}
int deletebook(books arr[], int size,char isbn[])
{

    int found=0;
    int index=0;
    int i=0;
    for(i=0; i<size; i++)
    {

        if(strcmp(arr[i].ISBN,isbn)==0)
        {

            found=1;
            index=i;
            break;

        }
        else
        {
            found=0;
        }

    }
    if(found==0)
    {

        printf("book not found\n");
    }
    for(int i=index; i<size-1; i++)
    {


        arr[i]=arr[i+1] ;


    }
    size--;
    return size;


}
void printBooks(books arr[], int size)
{
    if (size==0)
    {
        printf("No available books\n");
        return;
    }
    else
    {
        for (int i=0; i<size; i++)
        {

            printf("ISBN: %s\n", arr[i].ISBN);
            printf("Title: %s\n", arr[i].title);
            printf("Author Name: %s\n", arr[i].Author_name);
            printf("Quantity: %d\n", arr[i].quantity);
            printf("Price: %f\n", arr[i].price);
            printf("Publishing Date: %d-%d\n", arr[i].publication.month, arr[i].publication.year);

        }
    }
}
void saveBooks(books arr[],int size)
{
    FILE *f = fopen("books.txt", "W");
    if (f == NULL)
    {
        printf("file cannot open\n");
        return;
    }
    for (int i=0; i<size; i++)
    {

        fprintf(f,"%s,%s,%s,%d,%f,%d-%d",arr[i].ISBN,arr[i].title,arr[i].Author_name,arr[i].quantity,arr[i].price,arr[i].publication.month,arr[i].publication.year);


    }

    fclose(f);
    printf("Books are saved\n");
}
void displaymenu()
{


    printf("1-ADD\n");
    printf("2-delete\n");
    printf("3-search\n");
    printf("4-print\n");
    printf("5-save\n");
    printf("6-exit\n");
    printf("7-bubble sort\n");






}
void bublesort(books arr[], int size)
{


    for(int i=0; i<size-1; i++)
    {

        for(int j=0; j<size-1-i; j++)
        {


            if(strcmp(arr[j].title,arr[j+1].title)>0)
            {


                books temp=arr[j];
                arr[j]=arr[j+1];
                arr[j+1]=temp;


            }


        }




    }





}

int main()
{
    books arr[100];
    int count=loadbooks(arr);
    int choice;
    char isbn[100];
    while(1)
    {

        displaymenu();
        printf("enter your chocie:\n");
        scanf("%d",&choice);

        switch(choice)
        {


        case 1:
            printf("enter isbn:\n");
            scanf("%s",isbn);
            count=addbook(arr,count,isbn);
            break;
        case 2:
            printf("enter isbn:\n");
            scanf("%s",isbn);
            count=deletebook(arr,count,isbn);
            break;

        case 3:
            printf("enter isbn:\n");
            scanf("%s",isbn);
            searchbook(arr,count,isbn);
            break;

        case 4:
            printBooks(arr,count);
            break;

        case 5:
            saveBooks(arr,count);
            break;


             case 6:
        printf("exit and nothing save\n");
        return 0;


    case 7:

            books copy[100];
            for(int i=0; i<count; i++)
            {
                copy[i] = arr[i];
            }
            bublesort(copy, count);
            printBooks(copy, count);
            break;

    default:
        printf("valid command\n");



        }





    }


    return 0;
}
