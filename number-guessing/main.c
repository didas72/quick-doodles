#include <stdio.h>
#include <ctype.h>

int main()
{
	printf("Think of a number from 1 to 100.\n");
	
	int high = 100, low = 1;
	int attempts = 0;

	while (high - low > 1)
	{
		++attempts;
		int guess = (high + low) / 2;
		printf("My guess is %d. Is it (c)orrect, (l)ow or (h)igh?\n", guess);
		
		char answer;
		while ((answer = getc(stdin)) != -1 && isspace(answer));
		if (answer == -1)
		{
			printf("Goodbye!\n");
			return 0;
		}

		switch (answer)
		{
			case 'c':
				printf("Got it in %d attempts!\n", attempts);
				return 0;
			
			case 'l':
				low = guess;
				break;

			case 'h':
				high = guess;
				break;

			default:
				printf("I don't know what that means!\n");
				return 1;
		}
	}

	printf("Either you lied or picked a number outside the range!\n");
	return 0;
}
