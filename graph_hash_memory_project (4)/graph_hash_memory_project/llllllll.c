#include <stdio.h>
#include <stdlib.h>

struct node
{
    int data;
    struct node *next;
};

struct node* insertBegin(struct node* head, int val)
{
    struct node* temp = (struct node*)malloc(sizeof(struct node));
    temp->data = val;
    temp->next = head;
    return temp;
}

struct node* addTwoNumbers(struct node* l1, struct node* l2)
{
    struct node* result = NULL;
    int sum, carry = 0;

    while (l1 != NULL || l2 != NULL || carry != 0)
    {
        sum = carry;

        if (l1 != NULL)
        {
            sum += l1->data;
            l1 = l1->next;
        }

        if (l2 != NULL)
        {
            sum += l2->data;
            l2 = l2->next;
        }

        carry = sum / 10;
        result = insertBegin(result, sum % 10);
    }

    return result;
}

void display(struct node* head)
{
    while (head != NULL)
    {
        printf("%d", head->data);
        if (head->next != NULL)
            printf(" -> ");
        head = head->next;
    }
}

int main()
{
    struct node *l1 = NULL, *l2 = NULL, *result;

    l1 = insertBegin(l1, 5);
    l1 = insertBegin(l1, 4);
    l1 = insertBegin(l1, 2);

    l2 = insertBegin(l2, 2);
    l2 = insertBegin(l2, 7);
    l2 = insertBegin(l2, 5);

    result = addTwoNumbers(l1, l2);

    display(result);

    return 0;
}
